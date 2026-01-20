# app/generator.py
"""Utilities to generate a structured RepoPlan with an LLM.

This module:
- Loads environment variables from .env
- Loads an "Agent Tools" catalog (JSON)
- Builds prompts (system/user) using app.prompts.build_prompt_repo_plan_for_segment
- Calls ChatOpenAI with structured output enforced via Pydantic (RepoPlan)
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional, Tuple

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.prompts import build_prompt_repo_plan_for_segment
from app.structure_pydantic import RepoPlan

load_dotenv()


def _read_agent_tools() -> Optional[str]:
    """Read the tools catalog as a raw JSON string, if available.

    Priority:
    1) Path from AGENT_TOOLS_PATH (env)
    2) File next to this module: "Agent Tools.json"
    3) Common repo layouts: app/Agent Tools.json, app/agent_tools.json, etc.
    """
    candidates: list[Path] = []

    env_path = os.getenv("AGENT_TOOLS_PATH")
    if env_path:
        candidates.append(Path(env_path))

    here = Path(__file__).resolve().parent
    candidates.extend(
        [
            here / "Agent Tools.json",
            here / "agent_tools.json",
            here / "AgentTools.json",
            here / "tools.json",
            here.parent / "Agent Tools.json",
            here.parent / "agent_tools.json",
            Path.cwd() / "Agent Tools.json",
            Path.cwd() / "agent_tools.json",
            Path.cwd() / "app" / "Agent Tools.json",
            Path.cwd() / "app" / "agent_tools.json",
        ]
    )

    for p in candidates:
        try:
            if p.exists() and p.is_file():
                data = json.loads(p.read_text(encoding="utf-8"))
                return json.dumps(data, ensure_ascii=False, indent=2)
        except Exception:
            continue

    return None


def _make_llm() -> ChatOpenAI:
    """Create the ChatOpenAI client from environment variables."""
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    temperature = float(os.getenv("OPENAI_TEMPERATURE", "0"))
    return ChatOpenAI(model=model, temperature=temperature)


def build_prompts_for_segment(
    project_name: str,
    segment_json: str,
    project_context: Optional[str] = None,
) -> Tuple[str, str]:
    """
    Construit (system_prompt, human_prompt) en injectant automatiquement le tools_schema.
    """
    tools_schema = _read_agent_tools()  # source de vérité = Agent Tools.json
    system_text, human_text = build_prompt_repo_plan_for_segment(
        project_name=project_name,
        segment_json=segment_json,
        project_context=project_context,
        tools_schema=tools_schema,  # ✅ maintenant utilisé dans prompts.py
    )
    return system_text, human_text


def generate_repo_plan(system_text: str, human_message: str) -> RepoPlan:
    llm = _make_llm()
    llm_struct = llm.with_structured_output(RepoPlan, method="function_calling")

    messages = [
        SystemMessage(content=system_text),
        HumanMessage(content=human_message),
    ]

    try:
        return llm_struct.invoke(messages)

    except Exception as e:
        # Tentative 2: demander explicitement au modèle de corriger la STRUCTURE
        repair_human = f"""
Ta réponse précédente n'était PAS conforme au schéma RepoPlan et a échoué la validation.

ERREUR:
{str(e)}

Rappels :
- `files` = liste de fichiers
- chaque `files[i]` = objet avec `path` et `actions`
- `actions` = liste d'objets strictement de forme: {{"tool": "...", "args": {{...}}}}
- AUCUN objet contenant "path" ou "files" ne doit apparaître dans `actions`

Retourne UNIQUEMENT un JSON RepoPlan valide, sans texte.
"""

        repair_messages = [
            SystemMessage(content=system_text),
            HumanMessage(content=human_message),
            HumanMessage(content=repair_human),
        ]

        try:
            return llm_struct.invoke(repair_messages)
        except Exception as e2:
            raise RuntimeError(f"Erreur lors de la génération du plan (après retry): {e2}") from e2
