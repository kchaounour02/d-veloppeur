# app/test_dev.py
# Orchestrateur (boucle normale) :
# - Chaque itération : construit project_context (tree + outputs), demande un RepoPlan au LLM, exécute le plan.
# - STOP UNIQUEMENT quand run_npm_commands est exécuté (ou au moins tenté).
#
# Dépend de :
# - app.generator.build_prompts_for_segment (injecte tools_schema automatiquement)
# - app.generator.generate_repo_plan
# - app.repo_tools.execute_repo_plan

import json
import sys
import hashlib
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List

# Ajouter le répertoire parent au PYTHONPATH pour les imports
sys.path.append(str(Path(__file__).parent.parent))

from app.generator import build_prompts_for_segment, generate_repo_plan
from app.repo_tools import execute_repo_plan
from app.structure_pydantic import RepoPlan


# ----------------------------
# IO utils
# ----------------------------
def load_f1_spec(f1_path: str) -> Dict[str, Any]:
    with open(f1_path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_tree_text(root: Path, max_depth: int = 12) -> str:
    """Constitue un output façon `tree` (Unix)."""
    root = root.resolve()
    lines = [f"{root.name}/"]

    def walk(dir_path: Path, prefix: str, depth: int):
        if depth >= max_depth:
            lines.append(prefix + "└── … (max depth)")
            return

        try:
            entries = [p for p in dir_path.iterdir() if not p.name.startswith(".")]
        except Exception:
            return

        # dirs first, then files
        entries.sort(key=lambda p: (p.is_file(), p.name.lower()))

        for i, p in enumerate(entries):
            is_last = i == len(entries) - 1
            connector = "└── " if is_last else "├── "
            if p.is_dir():
                lines.append(prefix + connector + p.name + "/")
                walk(p, prefix + ("    " if is_last else "│   "), depth + 1)
            else:
                lines.append(prefix + connector + p.name)

    walk(root, "", 0)
    return "\n".join(lines)


def extract_tool_observations(results: List[str]) -> str:
    """
    Extrait uniquement les sorties utiles pour le LLM
    (READ_FILE / SEARCH_FILES).
    """
    blocks: List[str] = []
    for r in results:
        if isinstance(r, str) and (r.startswith("[READ_FILE]") or r.startswith("[SEARCH_FILES]")):
            blocks.append(r)
    return "\n\n".join(blocks)


def extract_action_outputs(results: List[str], max_chars: int = 20000) -> str:
    """
    Capture TOUTE la sortie d'exécution du plan (write/replace/rename/delete/errors/etc.).
    On tronque pour éviter de faire exploser la taille du project_context.
    """
    text = "\n".join(str(r) for r in results).strip()
    if not text:
        return ""
    if len(text) <= max_chars:
        return text
    # garde la fin (souvent la plus utile: erreurs / derniers changements)
    return "…(truncated)\n" + text[-max_chars:]


def make_project_context(repo_root: Path, tool_observations: str = "", action_outputs: str = "") -> str:
    """
    Contexte donné au LLM.
    - Toujours: tree du repo
    - Si dispo: outputs tools read/search (itération précédente)
    - Si dispo: outputs d'exécution des actions (itération précédente)
    """
    tree = build_tree_text(repo_root)

    ctx = [
        "=== REPO TREE ===",
        tree,
        "=== END REPO TREE ===",
    ]

    if tool_observations.strip():
        ctx += [
            "",
            "=== TOOL OBSERVATIONS (read/search outputs) ===",
            tool_observations,
            "=== END TOOL OBSERVATIONS ===",
        ]

    if action_outputs.strip():
        ctx += [
            "",
            "=== ACTION OUTPUTS (execution log) ===",
            action_outputs,
            "=== END ACTION OUTPUTS ===",
        ]

    return "\n".join(ctx)


def plan_fingerprint(plan: RepoPlan) -> str:
    data = plan.model_dump()
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def try_npm_build(repo_root: Path) -> Tuple[bool, str]:
    """Optionnel : test npm run build (debug)."""
    try:
        proc = subprocess.run(
            ["npm", "run", "build"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=900,
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        return proc.returncode == 0, out[-12000:]
    except Exception as e:
        return False, f"(build not executed) {e}"


def _plan_contains_run_npm(plan: RepoPlan) -> bool:
    """Vérifie si le plan contient une action run_npm_commands."""
    for f in plan.files:
        for a in (f.actions or []):
            if a.tool == "run_npm_commands":
                return True
    return False


def _results_show_npm_executed(results: List[str]) -> bool:
    """
    Détecte si run_npm_commands a été exécuté (succès ou erreur).
    repo_tools.py écrit typiquement :
      - ✅ Commandes npm exécutées avec succès : ...
      - ❌ Erreur lors de l'exécution des commandes npm : ...
    """
    joined = "\n".join(str(r) for r in results)
    return (
        "Commandes npm exécutées" in joined
        or "Erreur lors de l'exécution des commandes npm" in joined
        or "run_npm_commands" in joined
    )


# ----------------------------
# Orchestrateur (boucle normale)
# ----------------------------
def test_f1_orchestrator(max_iters: int = 10, run_build_check: bool = False):
    base_dir = Path(__file__).parent.parent
    f1_path = base_dir / "data" / "F1.json"

    # Dossier de sortie
    output_root = base_dir / "generated_output"
    output_root.mkdir(exist_ok=True, parents=True)
    output_dir = output_root / "generated_files"
    output_dir.mkdir(exist_ok=True, parents=True)

    f1_spec = load_f1_spec(str(f1_path))
    segment_json = json.dumps(f1_spec, ensure_ascii=False, indent=2)

    last_fp: Optional[str] = None

    # Mémoire des sorties tools (réinjectées au tour suivant)
    tool_observations = ""
    action_outputs = ""

    for it in range(1, max_iters + 1):
        print("\n==============================")
        print(f"🔁 Itération {it}/{max_iters}")
        print("==============================")

        # ✅ Contexte = tree + outputs read/search + outputs d'exécution précédents
        project_context = make_project_context(output_dir, tool_observations, action_outputs)

        # ✅ Sauvegarder le context vu par le LLM
        ctx_path = output_root / f"project_context_iter{it}.txt"
        ctx_path.write_text(project_context, encoding="utf-8")
        print(f"✅ project_context sauvegardé : {ctx_path}")

        # ✅ build_prompts_for_segment injecte tools_schema automatiquement (Agent Tools.json)
        system_prompt, human_message = build_prompts_for_segment(
            project_name="TestF1",
            segment_json=segment_json,
            project_context=project_context,
        )

        plan = generate_repo_plan(system_prompt, human_message)

        plan_path = output_root / f"plan_iter{it}.json"
        plan_path.write_text(
            json.dumps(plan.model_dump(), ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"✅ Plan sauvegardé : {plan_path}")

        fp = plan_fingerprint(plan)
        if last_fp and fp == last_fp:
            print("🟡 Plan identique au précédent (info).")
        last_fp = fp

        print("🚀 Exécution du plan...")
        results = execute_repo_plan(plan, str(output_dir))
        for r in results:
            print(f"- {r}")

        # ✅ (1) Observations LLM: uniquement READ/SEARCH
        tool_observations = extract_tool_observations(results)

        # ✅ (2) Action outputs: tout le log d’exécution (write/replace/etc.)
        action_outputs = extract_action_outputs(results)

        # ✅ Sauvegarder séparément (optionnel mais utile)
        obs_path = output_root / f"tool_observations_iter{it}.txt"
        obs_path.write_text(tool_observations, encoding="utf-8")
        print(f"✅ tool_observations sauvegardées : {obs_path}")

        act_path = output_root / f"action_outputs_iter{it}.txt"
        act_path.write_text(action_outputs, encoding="utf-8")
        print(f"✅ action_outputs sauvegardés : {act_path}")

        # STOP UNIQUEMENT si run_npm_commands est présent dans le plan OU a été exécuté/tenté
        if _plan_contains_run_npm(plan) or _results_show_npm_executed(results):
            print("🛑 run_npm_commands détecté/exécuté → arrêt du processus.")
            break

        # Build check optionnel (debug)
        if run_build_check:
            print("🏗️  npm run build (debug)...")
            ok, log = try_npm_build(output_dir)
            log_path = output_root / f"build_log_iter{it}.txt"
            log_path.write_text(log, encoding="utf-8")
            if ok:
                print("🟢 Build OK (info).")
            else:
                print("🔴 Build KO (info). Voir:", log_path)

    print("\n✅ Terminé. Repo généré:", output_dir)


if __name__ == "__main__":
    test_f1_orchestrator(max_iters=10, run_build_check=False)
