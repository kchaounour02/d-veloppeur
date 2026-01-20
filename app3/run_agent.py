import shutil
from pathlib import Path

from interactive_agent import run_interactive_agent

HERE = Path(__file__).resolve()
PROJECT_ROOT = HERE.parents[1]   # .../Test_dev
APP2_DIR = HERE.parent           # .../Test_dev/app2


TOOLS_PATH = APP2_DIR / "Agent Tools.json"
HTML_SOURCES = [
    (APP2_DIR / "page1.html", Path("app3") / "page1.html"),
    (APP2_DIR / "page2.html", Path("app3") / "page2.html"),
]


# Repo target (dossier où le projet Next.js est écrit)
BASE_PATH = PROJECT_ROOT / "generated_output" / "generated_files"

def _has_next_scaffold(path: Path) -> bool:
    """
    Detect whether a valid Next.js (App Router + src dir) scaffold already exists.
    We use this to avoid re-scaffolding / reinstalling on every run.
    """
    return (
        (path / "package.json").exists()
        and (path / "src" / "app" / "layout.tsx").exists()
        and (path / "src" / "app" / "globals.css").exists()
    )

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
    

    if not TOOLS_PATH.exists():
        raise FileNotFoundError(f"TOOLS_PATH introuvable: {TOOLS_PATH}")

    # Ensure output dir exists and is empty (important for create-next-app)
    # Ensure output dir exists (only reset if scaffold is missing)
    if not _has_next_scaffold(BASE_PATH):
        _reset_output_dir(BASE_PATH)
    else:
        BASE_PATH.mkdir(parents=True, exist_ok=True)

    # Ensure the HTML exists inside the generated repo so the agent can read it via read_file
    for src, rel_dst in HTML_SOURCES:
        if not src.exists():
            raise FileNotFoundError(f"HTML source introuvable: {src}")

        dst = BASE_PATH / rel_dst
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)




    # Run agent
    out = run_interactive_agent(
        base_path=str(BASE_PATH),
        tools_json_path=str(TOOLS_PATH),
        max_steps=50,
    )

    print("\n=== AGENT OUTPUT ===\n", out)
    print("\nRepo output path:", str(BASE_PATH))


if __name__ == "__main__":
    main()