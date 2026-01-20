import json
import shutil
from pathlib import Path

from interactive_agent import run_interactive_agent

HERE = Path(__file__).resolve()
PROJECT_ROOT = HERE.parents[1]   # .../Test_dev
APP2_DIR = HERE.parent           # .../Test_dev/app2

SEGMENT_PATH = APP2_DIR / "F5.json"
TOOLS_PATH = APP2_DIR / "Agent Tools.json"

# Repo target (dossier où le projet Next.js est écrit)
BASE_PATH = PROJECT_ROOT / "generated_output" / "generated_files"


def _reset_output_dir(path: Path) -> None:
    """
    Make runs reproducible: create-next-app works best in an empty directory.
    We remove previous generated content to avoid scaffold conflicts.
    """
    if path.exists():
        # Remove all content under BASE_PATH (keep the folder itself)
        for child in path.iterdir():
            if child.is_dir():
                shutil.rmtree(child, ignore_errors=True)
            else:
                try:
                    child.unlink()
                except Exception:
                    pass
    else:
        path.mkdir(parents=True, exist_ok=True)


def main():
    if not SEGMENT_PATH.exists():
        raise FileNotFoundError(f"SEGMENT_PATH introuvable: {SEGMENT_PATH}")

    if not TOOLS_PATH.exists():
        raise FileNotFoundError(f"TOOLS_PATH introuvable: {TOOLS_PATH}")

    # Ensure output dir exists and is empty (important for create-next-app)
    _reset_output_dir(BASE_PATH)

    # Load segment JSON
    segment_json = json.loads(SEGMENT_PATH.read_text(encoding="utf-8"))

    # Run agent
    out = run_interactive_agent(
        base_path=str(BASE_PATH),
        segment_json=segment_json,
        tools_json_path=str(TOOLS_PATH),
        max_steps=50,
    )

    print("\n=== AGENT OUTPUT ===\n", out)
    print("\nRepo output path:", str(BASE_PATH))


if __name__ == "__main__":
    main()