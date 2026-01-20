from __future__ import annotations
from typing import Annotated, List, Literal, Optional, Union
from pydantic import BaseModel, Field, ConfigDict

ToolName = Literal[
    "read_file",
    "search_files",
    "write_file",
    "replace_lines",
    "rename_file",
    "delete_file",
    "add_dependency",
    "remove_dependency",
    "run_npm_commands",
    "run_shell",
    "read_terminal_logs",
]

# -------------------------
# Tool args (ALIGNÉS Agent Tools.json)
# -------------------------

class ReadFileArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    file_path: str
    lines: Optional[str] = None  # ex: "1-200, 450-520"

class SearchFilesArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str                    # regex
    include_pattern: str          # glob
    exclude_pattern: Optional[str] = None
    case_sensitive: bool = False  # défaut

class WriteFileArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    file_path: str
    content: str

class ReplaceLinesArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    file_path: str
    search: str
    first_replaced_line: int
    last_replaced_line: int
    replace: str

class RenameFileArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    original_file_path: str
    new_file_path: str

class DeleteFileArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    file_path: str

class AddDependencyArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    package: str                  # "name@version" ou "name"

class RemoveDependencyArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    package: str

class RunNpmCommandsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    command: Literal["install", "dev", "build", "install_and_dev", "install_and_build"]

class RunShellArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    command: str
    timeout_s: int = Field(default=1200, ge=1, le=3600)

class ReadTerminalLogsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    log_type: Literal["error", "warning", "all"] = "all"
    max_lines: int = Field(50, ge=1, le=1000)
    search_term: Optional[str] = None
    # pas de log_file dans Agent Tools.json

