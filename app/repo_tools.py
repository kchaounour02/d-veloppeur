import subprocess
import re
import fnmatch
from pathlib import Path
from typing import List, Union, Optional, Dict, Any, Tuple

from app.structure_pydantic import (
    RepoPlan,
    ReadFileArgs,
    WriteFileArgs,
    ReplaceLinesArgs,
    RenameFileArgs,
    DeleteFileArgs,
    SearchFilesArgs,
)


def _safe_resolve_under(base: Path, path: Union[str, Path]) -> Path:
    """Resolve path under base, ensuring it doesn't escape the base directory."""
    base = base.resolve()
    target = (base / path).resolve()
    if base not in target.parents and target != base:
        raise ValueError(f"Chemin en dehors du répertoire de base : {path}")
    return target


def _parse_line_ranges(ranges: str) -> List[Tuple[int, int]]:
    """
    Parse "1-200, 450-520" into [(1,200),(450,520)].
    Ignores invalid segments silently.
    """
    out: List[Tuple[int, int]] = []
    for part in ranges.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" not in part:
            continue
        a, b = part.split("-", 1)
        try:
            start = int(a.strip())
            end = int(b.strip())
            if start <= 0 or end <= 0:
                continue
            if end < start:
                start, end = end, start
            out.append((start, end))
        except Exception:
            continue
    return out


def _execute_read_file(base_path: Path, args: ReadFileArgs) -> str:
    file_path = _safe_resolve_under(base_path, args.file_path)
    try:
        content = file_path.read_text(encoding="utf-8")
        if args.lines:
            lines = content.splitlines()
            selected: List[str] = []
            for (start, end) in _parse_line_ranges(args.lines):
                # Convert to 0-based
                s = max(start - 1, 0)
                e = min(end, len(lines))
                if s < e:
                    selected.extend(lines[s:e])
            content = "\n".join(selected)
        return f"[READ_FILE] {args.file_path}\n{content}"
    except Exception as e:
        return f"❌ Erreur lors de la lecture de {args.file_path} : {str(e)}"


def _execute_write_file(base_path: Path, args: WriteFileArgs) -> str:
    file_path = _safe_resolve_under(base_path, args.file_path)
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(args.content, encoding="utf-8")
        return f"✅ Fichier écrit : {args.file_path}"
    except Exception as e:
        return f"❌ Erreur lors de l'écriture de {args.file_path} : {str(e)}"


def _execute_replace_lines(base_path: Path, args: ReplaceLinesArgs) -> str:
    file_path = _safe_resolve_under(base_path, args.file_path)
    try:
        content = file_path.read_text(encoding="utf-8").splitlines()
        start, end = args.first_replaced_line - 1, args.last_replaced_line

        replacement_lines = args.replace.splitlines()
        new_content = content[:start] + replacement_lines + content[end:]

        file_path.write_text("\n".join(new_content) + "\n", encoding="utf-8")
        return f"✅ Lignes remplacées dans {args.file_path}"
    except Exception as e:
        return f"❌ Erreur lors du remplacement des lignes dans {args.file_path} : {str(e)}"



def _execute_rename_file(base_path: Path, args: RenameFileArgs) -> str:
    try:
        src = _safe_resolve_under(base_path, args.original_file_path)
        dst = _safe_resolve_under(base_path, args.new_file_path)
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
        return f"✅ Fichier renommé : {args.original_file_path} -> {args.new_file_path}"
    except Exception as e:
        return f"❌ Erreur lors du renommage : {str(e)}"


def _execute_delete_file(base_path: Path, args: DeleteFileArgs) -> str:
    file_path = _safe_resolve_under(base_path, args.file_path)
    try:
        file_path.unlink()
        return f"✅ Fichier supprimé : {args.file_path}"
    except Exception as e:
        return f"❌ Erreur lors de la suppression de {args.file_path} : {str(e)}"


def _execute_search_files(base_path: Path, args: SearchFilesArgs) -> str:
    """
    Regex-based search across files:
    - include_pattern: glob
    - exclude_pattern: glob
    - case_sensitive: bool
    """
    try:
        include_pattern = args.include_pattern or "**/*"
        exclude_pattern = args.exclude_pattern
        flags = 0 if args.case_sensitive else re.IGNORECASE

        regex = re.compile(args.query, flags)
        matches: List[str] = []

        for file_path in base_path.glob(include_pattern):
            if not file_path.is_file():
                continue

            rel = str(file_path.relative_to(base_path))

            if exclude_pattern and fnmatch.fnmatch(rel, exclude_pattern):
                continue

            try:
                content = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue

            if regex.search(content):
                matches.append(rel)

        if matches:
            return "[SEARCH_FILES] matches:\n" + "\n".join(f"- {m}" for m in matches[:200])
        return "[SEARCH_FILES] no matches"

    except Exception as e:
        return f"❌ Erreur lors de la recherche : {str(e)}"


def run_npm_commands(command: str, cwd: Union[str, Path]) -> Dict[str, Any]:
    """
    Exécute des commandes npm dans le répertoire du projet.

    command: 'install', 'dev', ou 'install_and_dev'
    """
    cwd = Path(cwd).resolve()
    results: Dict[str, Any] = {
        "status": "success",
        "output": "",
        "error": "",
        "command": command,
    }

    def run_command(cmd: List[str]) -> bool:
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(cwd),
                capture_output=True,
                text=True,
            )
            results["output"] += f"\n$ {' '.join(cmd)}\n{proc.stdout or ''}"
            if proc.stderr:
                results["error"] += f"\nErreur pendant '{' '.join(cmd)}':\n{proc.stderr}"
            return proc.returncode == 0
        except Exception as e:
            results["status"] = "error"
            results["error"] += f"\nException pendant l'exécution de '{cmd}': {str(e)}"
            return False

    try:
        if command == "install":
            ok = run_command(["npm", "install"])
        elif command == "dev":
            ok = run_command(["npm", "run", "dev"])
        elif command == "install_and_dev":
            ok = run_command(["npm", "install"]) and run_command(["npm", "run", "dev"])
        else:
            raise ValueError(f"Commande non supportée: {command}")

        if not ok:
            results["status"] = "error"

    except Exception as e:
        results["status"] = "error"
        results["error"] += str(e)

    return results


def _execute_add_dependency(base_path: Path, package: str) -> str:
    try:
        proc = subprocess.run(
            ["npm", "install", package],
            cwd=str(base_path),
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            return f"✅ Dépendance installée : {package}"
        return f"❌ Erreur npm install {package}:\n{proc.stdout}\n{proc.stderr}"
    except Exception as e:
        return f"❌ Exception npm install {package}: {e}"


def _execute_remove_dependency(base_path: Path, package: str) -> str:
    try:
        proc = subprocess.run(
            ["npm", "uninstall", package],
            cwd=str(base_path),
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            return f"✅ Dépendance supprimée : {package}"
        return f"❌ Erreur npm uninstall {package}:\n{proc.stdout}\n{proc.stderr}"
    except Exception as e:
        return f"❌ Exception npm uninstall {package}: {e}"


def read_terminal_logs(
    log_type: str = "all",
    max_lines: int = 50,
    search_term: Optional[str] = None,
    log_file: Optional[Union[str, Path]] = None,
) -> str:
    """
    Lit et filtre des logs à partir d'un fichier (si fourni).
    Note: Agent Tools.json ne fournit pas log_file dans l'outil; donc ce tool sert surtout
    si toi tu l'appelles manuellement avec un fichier.
    """
    try:
        if not log_file:
            return (
                "⚠️ Aucun fichier de log spécifié. "
                "Veuillez spécifier un fichier avec le paramètre 'log_file'."
            )

        log_file = Path(log_file)
        if not log_file.exists():
            return f"❌ Le fichier de log n'existe pas : {log_file}"

        lines = log_file.read_text(encoding="utf-8", errors="ignore").splitlines()

        filtered: List[str] = []
        for line in lines:
            low = line.lower()
            if log_type == "error" and "error" not in low:
                continue
            if log_type == "warning" and "warn" not in low:
                continue
            if search_term and search_term.lower() not in low:
                continue
            filtered.append(line)

        result_lines = filtered[-max_lines:] if max_lines > 0 else filtered
        if not result_lines:
            return "Aucun log ne correspond aux critères."

        header = f"Logs (type={log_type}, max_lignes={max_lines}"
        if search_term:
            header += f", recherche='{search_term}'"
        header += ")\n\n"

        return header + "\n".join(result_lines)

    except Exception as e:
        return f"❌ Erreur lors de la lecture des logs : {str(e)}"


def execute_repo_plan(plan: RepoPlan, base_path: Union[str, Path]) -> List[str]:
    """
    Exécute un RepoPlan (généré par le LLM).
    """
    base_path = Path(base_path).resolve()
    results: List[str] = []

    for file_action in plan.files:
        results.append(f"📝 Traitement du fichier : {file_action.path}")

        # Exécuter les actions
        for action in file_action.actions:
            try:
                if action.tool == "read_file":
                    results.append(_execute_read_file(base_path, action.args))

                elif action.tool == "search_files":
                    results.append(_execute_search_files(base_path, action.args))

                elif action.tool == "write_file":
                    results.append(_execute_write_file(base_path, action.args))

                elif action.tool == "replace_lines":
                    results.append(_execute_replace_lines(base_path, action.args))

                elif action.tool == "rename_file":
                    results.append(_execute_rename_file(base_path, action.args))

                elif action.tool == "delete_file":
                    results.append(_execute_delete_file(base_path, action.args))

                elif action.tool == "add_dependency":
                    results.append(_execute_add_dependency(base_path, action.args.package))

                elif action.tool == "remove_dependency":
                    results.append(_execute_remove_dependency(base_path, action.args.package))

                elif action.tool == "run_npm_commands":
                    npm_result = run_npm_commands(
                        command=action.args.command,
                        cwd=base_path,
                    )
                    if npm_result["status"] == "success":
                        results.append(f"✅ Commandes npm exécutées avec succès : {action.args.command}")
                        if npm_result.get("output"):
                            results.append("Sortie :\n" + npm_result["output"])
                    else:
                        results.append(f"❌ Erreur lors de l'exécution des commandes npm : {action.args.command}")
                        if npm_result.get("error"):
                            results.append("Erreur :\n" + npm_result["error"])

                elif action.tool == "read_terminal_logs":
                    # Tool défini dans Agent Tools.json sans log_file,
                    # ici on ne peut donc lire que si tu fournis un fichier toi-même.
                    log_result = read_terminal_logs(
                        log_type=action.args.log_type,
                        max_lines=action.args.max_lines,
                        search_term=action.args.search_term,
                        log_file=None,
                    )
                    results.append("📜 Logs du terminal :\n" + log_result)

                else:
                    results.append(f"⚠️ Action non reconnue : {action.tool}")

            except Exception as e:
                results.append(f"❌ Erreur lors de l'exécution de l'action {action.tool} : {str(e)}")

    return results
