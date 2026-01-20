import json
import os
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
# from langchain_anthropic import ChatAnthropic


from prompts import build_prompt_interactive_agent_for_segment

from repo_tools import (
    tool_add_dependency,
    tool_delete_file,
    tool_read_file,
    tool_read_terminal_logs,
    tool_remove_dependency,
    tool_rename_file,
    tool_replace_lines,
    tool_run_npm_commands,
    tool_run_shell,
    tool_search_files,
    tool_write_file,
)

# Charge .env depuis le dossier parent (Test_dev/.env)
load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")
if not os.getenv("OPENAI_API_KEY"):
    raise RuntimeError("OPENAI_API_KEY missing after load_dotenv (check Test_dev/.env)")

TOOL_IMPL: Dict[str, Callable[..., Any]] = {
    "read_file": tool_read_file,
    "search_files": tool_search_files,
    "write_file": tool_write_file,
    "replace_lines": tool_replace_lines,
    "rename_file": tool_rename_file,
    "delete_file": tool_delete_file,
    "add_dependency": tool_add_dependency,
    "remove_dependency": tool_remove_dependency,
    "run_npm_commands": tool_run_npm_commands,
    "run_shell": tool_run_shell,
    "read_terminal_logs": tool_read_terminal_logs,
}


def load_tools_schema(path: str) -> List[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_langchain_tools(tools_schema: List[dict]) -> List[dict]:
    tools = []
    for t in tools_schema:
        tools.append(
            {
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t.get("description", ""),
                    "parameters": t.get("parameters", {"type": "object", "properties": {}}),
                },
            }
        )
    return tools


def _looks_like_npm_failure(npm_tool_result: str) -> bool:
    s = (npm_tool_result or "").lower()

    if "❌ npm" in (npm_tool_result or "") and "failed" in s:
        return True

    bad_markers = [
        "error evaluating node.js code",
        "unable to acquire lock",
        "module not found",
        "cannot find module",
        "can't resolve",
        "failed to compile",
        "typescript error",
        "ts(",
        "syntaxerror",
        "referenceerror",
        "cannot read properties",
        "error:",
        "⨯",
    ]
    return any(m in s for m in bad_markers)


def _looks_like_dev_ready(npm_tool_result: str) -> bool:
    s = (npm_tool_result or "").lower()
    good_markers = [
        "ready in",
        "local:",
        "http://localhost",
        "✓ ready",
        "starting...",
    ]
    return any(m in s for m in good_markers) and not _looks_like_npm_failure(npm_tool_result)


def _looks_like_npm_success(npm_tool_result: str) -> bool:
    return (npm_tool_result or "").lstrip().startswith("✅")


def _print_preview(tool_name: str, result: str) -> None:
    if tool_name in ("run_npm_commands", "run_shell"):
        limit = 4000
        print(f"\n===== {tool_name.upper()} RESULT (first 4000 chars) =====")
        print((result or "")[:limit])
        if result and len(result) > limit:
            print("... (truncated)")
        print(f"===== END {tool_name.upper()} RESULT =====\n")
    else:
        limit = 250
        print("Result (first 250 chars):", (result or "")[:limit])


def run_interactive_agent(
    base_path: str,
    tools_json_path: str,
    max_steps: int = 50,
):
    base_path = str(Path(base_path).resolve())

    tools_schema = load_tools_schema(tools_json_path)
    tools = build_langchain_tools(tools_schema)

    system, user = build_prompt_interactive_agent_for_segment(
        project_name="Devoue Repo",
        project_context=f"BASE_PATH:\n{base_path}\n",
        tools_schema=json.dumps(tools_schema, ensure_ascii=False, indent=2),
    )

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0).bind_tools(tools)

    messages: List[Any] = [
        SystemMessage(content=system),
        HumanMessage(content=user),
    ]

    no_match_streak = 0

    last_npm_result: Optional[str] = None
    last_npm_command: Optional[str] = None

    build_validated = False
    


    for step in range(1, max_steps + 1):
        ai = llm.invoke(messages)

        print(f"\n--- STEP {step}/{max_steps} ---")
        if getattr(ai, "tool_calls", None):
            print("Tool calls:", [tc["name"] for tc in ai.tool_calls])
        else:
            print("Final content (first 400 chars):", (ai.content or "")[:400])

        if not getattr(ai, "tool_calls", None):
            messages.append(ai)

            if ai.content and "DONE" in ai.content.strip().upper() and build_validated:
                return "DONE"

            if ai.content and "DONE" in ai.content.strip().upper() and not build_validated:
                messages.append(
                    HumanMessage(
                        content=(
                            "You attempted to finish, but build validation has not passed yet. "
                            "First ensure ALL required screens + API routes inferred from the HTML are implemented (no placeholder).\n"
                            "Then run run_npm_commands(command='build') and fix errors until build passes, then return DONE.\n\n"
                            "Also verify feature completeness from the HTML: screens, navigation, inputs, actions, and empty/fallback states."
                        )
                    )
                )
                continue

            return ai.content or ""

        messages.append(ai)

        for tc in ai.tool_calls:
            tool_name = tc["name"]
            tool_args = tc.get("args", {}) or {}

            if tool_name not in TOOL_IMPL:
                result = f"ERROR: Tool '{tool_name}' not implemented on runner."
                print("\nExecuting:", tool_name, "args=", tool_args)
                _print_preview(tool_name, result)
            else:
                try:
                    print("\nExecuting:", tool_name, "args=", tool_args)

                    if tool_name == "run_npm_commands":
                        last_npm_command = str(tool_args.get("command") or "")
                        print(">>> npm is running (this may take a while for install/build/dev)...")

                    if tool_name == "run_shell":
                        print(">>> shell is running (this may take a while)...")

                    result = TOOL_IMPL[tool_name](base_path=base_path, **tool_args)

                    if not isinstance(result, str):
                        result = json.dumps(result, ensure_ascii=False, indent=2)

                    _print_preview(tool_name, result)

                except Exception as e:
                    result = f"ERROR executing {tool_name}: {repr(e)}"
                    _print_preview(tool_name, result)

            if tool_name == "search_files" and isinstance(result, str) and "[SEARCH_FILES] no matches" in result:
                no_match_streak += 1
            else:
                no_match_streak = 0

            if tool_name == "run_npm_commands" and isinstance(result, str):
                last_npm_result = result

            messages.append(ToolMessage(content=result, tool_call_id=tc["id"]))

        # ✅ fallback repo vide = scaffold + FEATURE (pas juste scaffold)
        if no_match_streak >= 2:
            messages.append(
                HumanMessage(
                    content=(
                        "Repo seems empty (search_files returned no matches multiple times).\n"
                        "DO NOT STOP at a minimal placeholder.\n\n"
                        "You must:\n"
                        "1) Scaffold a proper Next.js + TypeScript + Tailwind project.\n"
                        "   - Prefer create-next-app via run_shell if available.\n"
                        "2) Immediately implement the feature inferred from the HTML file (read it with read_file):\n"
                        "   - Create all screens inferred from the HTML (pages/sections/forms)\n"

                        "   - Implement navigation flows\n"
                        "   - Build the UI form for inputs\n"
                        "   - Display outputs (results list)\n"
                        "   - Implement alternative scenario (no results => fallback action)\n"
                        "3) First implement ALL screens + API routes inferred from the HTML (no placeholder).\n"
                        "   Only AFTER implementation is complete: validate with run_npm_commands(command='build') until it passes.\n"

                    )
                )
            )
            no_match_streak = 0

        # After npm: enforce validation rules
        if last_npm_result is not None and last_npm_command is not None:
            if last_npm_command in ("dev", "install_and_dev") and _looks_like_dev_ready(last_npm_result):
                messages.append(
                    HumanMessage(
                        content=(
                            "Dev server is ready. Continue implementing ALL required screens + API routes inferred from the HTML. "
                            "Do NOT run build yet. Only run: run_npm_commands(command='build') once the implementation is complete. "
                            "After build, if it fails, fix the referenced errors and rerun build until it passes. "
                            "Only when build passes AND feature is complete, return exactly DONE."
                        )
                    )
                )
                last_npm_result = None
                last_npm_command = None
                continue

            if last_npm_command == "build" and _looks_like_npm_success(last_npm_result) and not _looks_like_npm_failure(last_npm_result):
                build_validated = True
                messages.append(
                    HumanMessage(
                        content=(
                            "Build passed. Before returning DONE, verify feature completeness from the HTML-derived UI:\n"

                            "- all screens exist\n"
                            "- navigation implemented\n"
                            "- inputs exist and affect results\n"
                            "- results list rendered\n"
                            "- alternative scenario implemented\n"
                            "If complete, return exactly DONE."
                        )
                    )
                )
                last_npm_result = None
                last_npm_command = None
                continue

            if _looks_like_npm_failure(last_npm_result):
                messages.append(
                    HumanMessage(
                        content=(
                            "The last npm output contains errors. Fix them and validate with build.\n"
                            "Steps:\n"
                            "1) Identify file paths or packages mentioned in the npm output.\n"
                            "2) read_file the referenced files.\n"
                            "3) Apply fixes by reading the file then rewriting the FULL file using write_file.\n"

                            "4) If a package is missing, install it with add_dependency.\n"
                            "5) Re-run: run_npm_commands(command='build').\n"
                            "Repeat until build passes, then continue implementing missing feature parts if any."
                        )
                    )
                )
                last_npm_result = None
                last_npm_command = None
                continue

            last_npm_result = None
            last_npm_command = None

    return "STOP: max_steps reached"