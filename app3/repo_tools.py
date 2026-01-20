import os
import shutil
import subprocess
import re
import fnmatch
import time
from pathlib import Path
from typing import List, Union, Optional, Dict, Any, Tuple

from structure_pydantic import (
    ReadFileArgs,
    WriteFileArgs,
    ReplaceLinesArgs,
    RenameFileArgs,
    DeleteFileArgs,
    SearchFilesArgs,
    RunShellArgs,
)


def _safe_resolve_under(base: Path, path: Union[str, Path]) -> Path:
    base = base.resolve()
    target = (base / path).resolve()
    if base not in target.parents and target != base:
        raise ValueError(f"Chemin en dehors du répertoire de base : {path}")
    return target


def _maybe_unescape_text(s: str) -> str:
    if not isinstance(s, str):
        return s

    if "\\n" in s or "\\t" in s or '\\"' in s or "\\r" in s:
        try:
            return bytes(s, "utf-8").decode("unicode_escape")
        except Exception:
            return (
                s.replace("\\r\\n", "\n")
                .replace("\\n", "\n")
                .replace("\\t", "\t")
                .replace('\\"', '"')
            )
    return s


def _parse_line_ranges(ranges: str) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    for part in ranges.split(","):
        part = part.strip()
        if not part or "-" not in part:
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
        fixed = _maybe_unescape_text(args.content)
        file_path.write_text(fixed, encoding="utf-8")
        return f"✅ Fichier écrit : {args.file_path}"
    except Exception as e:
        return f"❌ Erreur lors de l'écriture de {args.file_path} : {str(e)}"


def _execute_replace_lines(base_path: Path, args: ReplaceLinesArgs) -> str:
    file_path = _safe_resolve_under(base_path, args.file_path)
    try:
        content = file_path.read_text(encoding="utf-8").splitlines()
        start, end = args.first_replaced_line - 1, args.last_replaced_line

        replacement_text = _maybe_unescape_text(args.replace)
        replacement_lines = replacement_text.splitlines()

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


def _normalize_include_pattern(p: str) -> str:
    # Fix common patterns that break Path.glob on Windows
    if not p:
        return "**/*"
    p = p.strip()
    if p in (".", "./", ".\\"):
        return "**/*"
    if p == "*":
        return "**/*"
    return p


def _execute_search_files(base_path: Path, args: SearchFilesArgs) -> str:
    try:
        include_pattern = _normalize_include_pattern(args.include_pattern)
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


# -------------------------
# Subprocess helpers
# -------------------------

def _run_subprocess_stream_shell(
    command: str,
    cwd: Union[str, Path],
    timeout_s: Optional[int] = None
) -> Dict[str, Any]:
    """
    Run an arbitrary shell command and STREAM stdout/stderr in real time.
    shell=True uses the platform shell.
    """
    cwd = Path(cwd).resolve()
    env = os.environ.copy()

    try:
        proc = subprocess.Popen(
            command,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
            bufsize=1,
            universal_newlines=True,
            shell=True,
        )

        stdout_lines: List[str] = []
        start = time.time()

        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="")
            stdout_lines.append(line)

            if timeout_s and (time.time() - start) > timeout_s:
                proc.kill()
                return {
                    "returncode": None,
                    "stdout": "".join(stdout_lines),
                    "stderr": "",
                    "timed_out": True,
                }

        returncode = proc.wait()
        return {
            "returncode": returncode,
            "stdout": "".join(stdout_lines),
            "stderr": "",
            "timed_out": False,
        }

    except Exception as e:
        return {
            "returncode": None,
            "stdout": "",
            "stderr": f"Exception: {repr(e)}",
            "timed_out": False,
        }


# -------------------------
# NPM helpers (Windows-safe)
# -------------------------

def _resolve_npm_bin() -> str:
    for c in ["npm.cmd", "npm", "npm.exe"]:
        p = shutil.which(c)
        if p:
            return p
    return "npm.cmd" if os.name == "nt" else "npm"


def _run_subprocess_stream(
    cmd: List[str],
    cwd: Union[str, Path],
    timeout_s: Optional[int] = None
) -> Dict[str, Any]:
    cwd = Path(cwd).resolve()
    env = os.environ.copy()

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
            bufsize=1,
            universal_newlines=True,
        )

        stdout_lines: List[str] = []
        start = time.time()

        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="")
            stdout_lines.append(line)

            if timeout_s and (time.time() - start) > timeout_s:
                proc.kill()
                return {
                    "returncode": None,
                    "stdout": "".join(stdout_lines),
                    "stderr": "",
                    "timed_out": True,
                }

        returncode = proc.wait()
        return {
            "returncode": returncode,
            "stdout": "".join(stdout_lines),
            "stderr": "",
            "timed_out": False,
        }

    except Exception as e:
        return {
            "returncode": None,
            "stdout": "",
            "stderr": f"Exception: {repr(e)}",
            "timed_out": False,
        }


def run_npm_commands(command: str, cwd: Union[str, Path]) -> Dict[str, Any]:
    cwd = Path(cwd).resolve()
    npm = _resolve_npm_bin()

    results: Dict[str, Any] = {
        "status": "success",
        "output": "",
        "error": "",
        "command": command,
    }

    def run_command(cmd: List[str], timeout_s: Optional[int]) -> bool:
        r = _run_subprocess_stream(cmd, cwd=cwd, timeout_s=timeout_s)
        results["output"] += f"\n$ {' '.join(cmd)}\n{r['stdout']}"
        if r["stderr"]:
            results["error"] += f"\n[stderr]\n{r['stderr']}"

        if r["timed_out"]:
            results["output"] += "\n[info] Command timed out (expected for dev server or long install/build)."
            if cmd[:2] == [npm, "install"]:
                return False
            return True

        return r["returncode"] == 0

    try:
        if command == "install":
            ok = run_command([npm, "install"], timeout_s=600)

        elif command == "dev":
            ok = run_command([npm, "run", "dev"], timeout_s=25)

        elif command == "build":
            ok = run_command([npm, "run", "build"], timeout_s=600)

        elif command == "install_and_dev":
            ok = run_command([npm, "install"], timeout_s=600) and run_command([npm, "run", "dev"], timeout_s=25)

        elif command == "install_and_build":
            ok = run_command([npm, "install"], timeout_s=600) and run_command([npm, "run", "build"], timeout_s=600)

        else:
            raise ValueError(f"Commande non supportée: {command}")

        if not ok:
            results["status"] = "error"

    except Exception as e:
        results["status"] = "error"
        results["error"] += str(e)

    return results


def _execute_add_dependency(base_path: Path, package: str) -> str:
    npm = _resolve_npm_bin()
    r = _run_subprocess_stream([npm, "install", package], cwd=base_path, timeout_s=600)
    if r["returncode"] == 0:
        return f"✅ Dépendance installée : {package}"
    return f"❌ Erreur npm install {package}:\n{r['stdout']}\n{r.get('stderr','')}"


def _execute_remove_dependency(base_path: Path, package: str) -> str:
    npm = _resolve_npm_bin()
    r = _run_subprocess_stream([npm, "uninstall", package], cwd=base_path, timeout_s=600)
    if r["returncode"] == 0:
        return f"✅ Dépendance supprimée : {package}"
    return f"❌ Erreur npm uninstall {package}:\n{r['stdout']}\n{r.get('stderr','')}"


def _wrap_windows_auto_yes(cmd: str) -> str:
    """
    On Windows, there is no `yes` command.
    We force the confirmation using cmd.exe piping:
      cmd /c "echo y| npx ..."
    """
    cmd = cmd.strip()

    # Only wrap for commands known to prompt (npx create-next-app)
    if "npx" in cmd and "create-next-app" in cmd:
        safe = cmd.replace('"', '\\"')
        return f'cmd /c "echo y| {safe}"'

    return cmd


def _execute_run_shell(base_path: Path, args: RunShellArgs) -> str:
    """
    Executes arbitrary command in the repo base_path.
    On Windows, auto-answers 'y' for npx/create-next-app prompts.
    """
    cmd = (args.command or "").strip()
    if not cmd:
        return "❌ run_shell: command is empty"

    # ✅ Windows auto-confirm for create-next-app
    if os.name == "nt":
        cmd = _wrap_windows_auto_yes(cmd)

    print("\n[run_shell] EXECUTING COMMAND:")
    print(cmd)
    print("[run_shell] WORKDIR:", base_path)
    print("[run_shell] TIMEOUT:", args.timeout_s, "seconds\n")

    r = _run_subprocess_stream_shell(cmd, cwd=base_path, timeout_s=args.timeout_s)

    out = r.get("stdout", "") or ""
    err = r.get("stderr", "") or ""
    timed_out = bool(r.get("timed_out", False))
    code = r.get("returncode", None)

    if timed_out:
        return f"⚠️ run_shell timed out after {args.timeout_s}s\nCOMMAND:\n{cmd}\n\nOUTPUT:\n{out}\n{err}"

    if code == 0:
        return f"✅ run_shell success\nCOMMAND:\n{cmd}\n\nOUTPUT:\n{out}\n{err}"

    return f"❌ run_shell failed (code={code})\nCOMMAND:\n{cmd}\n\nOUTPUT:\n{out}\n{err}"


def read_terminal_logs(
    log_type: str = "all",
    max_lines: int = 50,
    search_term: Optional[str] = None,
    log_file: Optional[Union[str, Path]] = None,
) -> str:
    try:
        if not log_file:
            return "⚠️ Aucun fichier de log spécifié."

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

        return "\n".join(result_lines)

    except Exception as e:
        return f"❌ Erreur lors de la lecture des logs : {str(e)}"




# -------------------------
# Tool wrappers (tool_*)
# -------------------------

def tool_read_file(base_path: Union[str, Path], file_path: str, lines: Optional[str] = None) -> str:
    base_path = Path(base_path).resolve()
    args = ReadFileArgs(file_path=file_path, lines=lines)
    return _execute_read_file(base_path, args)


def tool_search_files(
    base_path: Union[str, Path],
    query: str,
    include_pattern: str = "**/*",
    exclude_pattern: Optional[str] = None,
    case_sensitive: bool = False,
) -> str:
    base_path = Path(base_path).resolve()
    args = SearchFilesArgs(
        query=query,
        include_pattern=include_pattern,
        exclude_pattern=exclude_pattern,
        case_sensitive=case_sensitive,
    )
    return _execute_search_files(base_path, args)


def tool_write_file(base_path: Union[str, Path], file_path: str, content: str) -> str:
    base_path = Path(base_path).resolve()
    content = _maybe_unescape_text(content)
    args = WriteFileArgs(file_path=file_path, content=content)
    return _execute_write_file(base_path, args)


def tool_replace_lines(
    base_path: Union[str, Path],
    file_path: str,
    search: str,
    first_replaced_line: int,
    last_replaced_line: int,
    replace: str,
) -> str:
    base_path = Path(base_path).resolve()
    replace = _maybe_unescape_text(replace)
    args = ReplaceLinesArgs(
        file_path=file_path,
        search=search,
        first_replaced_line=first_replaced_line,
        last_replaced_line=last_replaced_line,
        replace=replace,
    )
    return _execute_replace_lines(base_path, args)


def tool_rename_file(base_path: Union[str, Path], original_file_path: str, new_file_path: str) -> str:
    base_path = Path(base_path).resolve()
    args = RenameFileArgs(original_file_path=original_file_path, new_file_path=new_file_path)
    return _execute_rename_file(base_path, args)


def tool_delete_file(base_path: Union[str, Path], file_path: str) -> str:
    base_path = Path(base_path).resolve()
    args = DeleteFileArgs(file_path=file_path)
    return _execute_delete_file(base_path, args)


def tool_add_dependency(base_path: Union[str, Path], package: str) -> str:
    base_path = Path(base_path).resolve()
    return _execute_add_dependency(base_path, package)


def tool_remove_dependency(base_path: Union[str, Path], package: str) -> str:
    base_path = Path(base_path).resolve()
    return _execute_remove_dependency(base_path, package)


def tool_run_shell(base_path: Union[str, Path], command: str, timeout_s: int = 1200) -> str:
    base_path = Path(base_path).resolve()
    args = RunShellArgs(command=command, timeout_s=timeout_s)
    return _execute_run_shell(base_path, args)


def tool_run_npm_commands(base_path: Union[str, Path], command: str) -> str:
    base_path = Path(base_path).resolve()
    npm_result = run_npm_commands(command=command, cwd=base_path)

    out = npm_result.get("output") or ""
    err = npm_result.get("error") or ""

    if npm_result["status"] == "success":
        return f"✅ npm {command} success\nSTDOUT:\n{out}\nSTDERR:\n{err}"
    else:
        return f"❌ npm {command} failed\nSTDOUT:\n{out}\nSTDERR:\n{err}"


def tool_read_terminal_logs(
    base_path: Union[str, Path],
    log_type: str = "all",
    max_lines: int = 200,
    search_term: Optional[str] = None,
) -> str:
    return read_terminal_logs(log_type=log_type, max_lines=max_lines, search_term=search_term, log_file=None)