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
    "read_terminal_logs",
]

# -------------------------
# Tool args (ALIGNÉS Agent Tools.json)
# -------------------------

class ReadFileArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    file_path: str
    lines: Optional[str] = None  # ex: "1-200, 450-520" (comme Agent Tools.json) :contentReference[oaicite:3]{index=3}

class SearchFilesArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str                    # regex
    include_pattern: str          # glob
    exclude_pattern: Optional[str] = None
    case_sensitive: bool = False  # défaut :contentReference[oaicite:4]{index=4}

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
    new_file_path: str            # :contentReference[oaicite:5]{index=5}

class DeleteFileArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    file_path: str

class AddDependencyArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    package: str                  # "name@version" ou "name" :contentReference[oaicite:6]{index=6}

class RemoveDependencyArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    package: str                  # :contentReference[oaicite:7]{index=7}

class RunNpmCommandsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    command: Literal["install", "dev", "install_and_dev"]  # :contentReference[oaicite:8]{index=8}

class ReadTerminalLogsArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    log_type: Literal["error", "warning", "all"] = "all"
    max_lines: int = Field(50, ge=1, le=1000)
    search_term: Optional[str] = None
    # pas de log_file dans Agent Tools.json :contentReference[oaicite:9]{index=9}

# -------------------------
# Tool actions (discriminated by "tool")
# -------------------------

class ReadFileAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["read_file"] = "read_file"
    args: ReadFileArgs

class SearchFilesAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["search_files"] = "search_files"
    args: SearchFilesArgs

class WriteFileAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["write_file"] = "write_file"
    args: WriteFileArgs

class ReplaceLinesAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["replace_lines"] = "replace_lines"
    args: ReplaceLinesArgs

class RenameFileAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["rename_file"] = "rename_file"
    args: RenameFileArgs

class DeleteFileAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["delete_file"] = "delete_file"
    args: DeleteFileArgs

class AddDependencyAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["add_dependency"] = "add_dependency"
    args: AddDependencyArgs

class RemoveDependencyAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["remove_dependency"] = "remove_dependency"
    args: RemoveDependencyArgs

class RunNpmCommandsAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["run_npm_commands"] = "run_npm_commands"
    args: RunNpmCommandsArgs

class ReadTerminalLogsAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["read_terminal_logs"] = "read_terminal_logs"
    args: ReadTerminalLogsArgs

ToolAction = Annotated[
    Union[
        ReadFileAction,
        SearchFilesAction,
        WriteFileAction,
        ReplaceLinesAction,
        RenameFileAction,
        DeleteFileAction,
        AddDependencyAction,
        RemoveDependencyAction,
        RunNpmCommandsAction,
        ReadTerminalLogsAction,
    ],
    Field(discriminator="tool"),
]


# -------------------------
# Repo plan
# -------------------------

class RepoFilePlan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str
    actions: List[ToolAction] = Field(default_factory=list)
    description: Optional[str] = None
    content: Optional[str] = None

class RepoPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    feature_name: str
    description: Optional[str] = None   # ✅ ajoute cette ligne
    files: List[RepoFilePlan] = Field(default_factory=list)
