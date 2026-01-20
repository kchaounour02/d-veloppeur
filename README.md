### Overview
This application automates a two-step AI-driven workflow:
- It converts a natural-language product/feature specification into a structured functional model (domain/use cases) using an LLM.
- It then generates a repository plan (list of files with full code content) per functional segment, targeting a React 18 + TypeScript + Vite project.

The process is orchestrated by `app/main.py` and relies on:
- Structured LLM outputs bound to Pydantic models (`FunctionalModel`, `RepoPlan`).
- Prompt builders in `app/prompts.py` to guide the LLM.
- Utility functions in `app/tools.py` to split the model, validate constraints, and (optionally) materialize files from plans.
- LLM adapters in `app/generator.py` built on `langchain_openai` and `ChatOpenAI`.

### Key Components
- `app/structure_pydantic.py`
  - `FunctionalModel`: root model with `FunctionalPackages`, each holding a single `BusinessObject` and its `UseCases`.
  - `RepoPlan`: a project-wide plan with `project` and a list of `RepoAction` items, each describing a file to `create`/`update` with raw `content`.
- `app/prompts.py`
  - `build_prompt_functional_model(spec_text)`: Builds a strict instruction to map the input specification to a `FunctionalModel` via function calling.
  - `build_prompt_repo_plan_for_segment(project_name, segment_json)`: Produces a comprehensive system+user instruction to generate a `RepoPlan` for one segment, targeting React 18 + TS + Vite with quality and structure constraints.
- `app/generator.py`
  - `generate_functional_model(prompt)`: Calls the LLM and enforces `FunctionalModel` output using structured function calling.
  - `generate_repo_plan(system_text, user_text)`: Calls the LLM with `[SystemMessage, HumanMessage]` and enforces `RepoPlan` output.
- `app/tools.py`
  - `split_by_functional_packages(json_data) / split_by_functional_packages_text(json_data)`: Splits the full `FunctionalModel` into one-segment JSON snippets (one per `FunctionalPackage`).
  - `check_compilable_roles(plan)`: Performs technical checks for React 18 + Vite + optional Tailwind, and basic “business” presence checks (components/hooks/interactions). Returns a list of missing roles/violations and logs non-blocking warnings.
  - `apply_repo_plan(plan, base_dir)` and `apply_repo_plans(plans, base_dir)`: Utility to write the planned files to disk (create/update), ensuring directory creation and basic path hygiene.
- `app/main.py`
  - Orchestrates the pipeline end-to-end (load spec, generate functional model, segment it, generate per-segment plans, validate, and save artifacts under `out/`).

### Data Models (Pydantic)
- `FunctionalModel`
  - `FunctionalPackages: List[FunctionalPackage]`
- `FunctionalPackage`
  - `name: str`, `description?: str`, `businessObjects: List[BusinessObject]`
- `BusinessObject`
  - `name: str`, `description?: str`, `useCases: List[UseCase]`
- `UseCase`
  - `id: str`, `title: str`, `description: str`, optional `actor`, `preconditions`, `postconditions`, `mainScenario`, `alternativeScenarios`
- `RepoPlan`
  - `project: str`, `files: List[RepoAction]`
- `RepoAction`
  - `path: str`, `action: Literal["create","update"]`, optional `description: str`, `content: str` (raw file content)

### End-to-End Flow
1) Load configuration and input spec
   - Environment variables (see below) are loaded via `dotenv`.
   - Reads the specification text file at `SPEC_PATH` (defaults to `data/spec.md`).

2) Generate `FunctionalModel` (LLM #1)
   - `build_prompt_functional_model(spec_text)` produces a strict instruction to output exactly a `FunctionalModel`.
   - `generate_functional_model(prompt)` calls the OpenAI chat model with structured output enforcement, returning a Pydantic `FunctionalModel` instance.
   - The result is printed and saved to `out/functional_model.json` (configurable), with pretty JSON.

3) Segment the functional model
   - `split_by_functional_packages_text(fm_dict)` splits the model into multiple JSON string segments, each containing exactly one `FunctionalPackage` (and just enough surrounding structure). Each segment is saved to `out/segments/segment_XX.json`, and a consolidated list is saved to `out/segments/segments.json`.

4) Generate per-segment `RepoPlan` (LLM #2)
   - For each segment, `build_prompt_repo_plan_for_segment(project_name, segment_json)` constructs a system+user prompt instructing the LLM to produce a complete repo plan for that segment only.
   - `generate_repo_plan(system_text, user_text)` invokes the LLM with structured `RepoPlan` output.
   - The resulting plan is listed (file paths) and validated by `check_compilable_roles(plan)`.
   - Each plan is saved to `out/plans/repoplan_XX.json`.

5) Summary & Next steps
   - Prints a summary of how many plans were generated and a flattened list of all file paths proposed.
   - Suggests running a separate application step to apply the plans: `python -m app.apply_plans --input-dir out/plans` (note: `apply_plans` entry point is referenced in the message; writing files is handled by `apply_repo_plan(s)` within `tools.py`).

### LLM Behavior and Constraints
- Model usage
  - LLM client: `langchain_openai.ChatOpenAI`.
  - `generate_functional_model`: uses the model specified in `OPENAI_MODEL` (default `gpt-4o-mini`) with `temperature=0` and `with_structured_output(FunctionalModel, method="function_calling")`.
  - `generate_repo_plan`: uses `gpt-4.1-mini` (hardcoded), `temperature=0`, and `with_structured_output(RepoPlan)` with messages `[SystemMessage, HumanMessage]`.

- Prompted guarantees for the RepoPlan
  - Always include base React/Vite scaffold files:
    - `package.json`, `tsconfig.json`, `vite.config.ts`, `public/index.html` (with `<div id="root">`), `src/main.tsx` (using `createRoot`), `src/App.tsx`.
  - Derive domain artifacts per segment when a `BusinessObject` exists:
    - At least one file in `src/types/` for entities.
    - At least one hook in `src/hooks/` implementing major UseCase actions.
    - At least one UI component in `src/components/` for key interactions.
  - Handle persistence if mentioned (e.g., LocalStorage) with error handling and rollback.
  - Ensure all imports resolve to files included in the plan (no orphan imports).
  - All file `content` must be raw code (no escaped JSON-encoded code blocks, no prose).

### Technical Validation (`check_compilable_roles`)
- Base file presence
  - Checks for the required base files; flags missing ones with `base-fichiers-manquants`.
  - Prints non-blocking notices for missing recommended Tailwind files (`postcss.config.js`, `tailwind.config.js`, `src/styles/tailwind.css`).
- Path policy
  - Allows only:
    - The base files listed above, plus files under `src/components/`, `src/pages/`, `src/hooks/`, `src/lib/`, `src/styles/`, `src/types/`, `src/utils/`.
  - Forbids other root-level files (except required base) and arbitrary files under `public/` (aside from `public/index.html`).
- React 18 entrypoint
  - Requires `createRoot`, warns if `ReactDOM.render` is used.
  - Verifies a main entry (`src/main.*`) and a matching root container id referenced in code exists in `public/index.html`.
- Tailwind checks (if Tailwind usage detected)
  - Looks for presence of Tailwind configs and CSS setup; prints warnings if absent.
- Minimal “business” presence
  - Encourages at least one component or hook file, plus basic interactions or `localStorage` usage.

Returned value: a list of missing roles/violations; details also printed to stdout for developer guidance.

### File Writing Utilities
- `apply_repo_plan(plan, base_dir)`
  - Creates parent folders as needed.
  - `create` skips if target exists; `update` writes/creates.
  - Enforces relative paths (rejects absolute paths and traversal via `..`).
  - Returns the list of written absolute paths.
- `apply_repo_plans(plans, base_dir)`
  - Applies multiple plans and returns the combined list of written paths.

### Configuration and Environment Variables
- `OPENAI_MODEL`: Model name for LLM #1 (`generate_functional_model`). Default: `gpt-4o-mini`.
- `PROJECT_NAME`: Logical project name used inside prompts. Default: `mon-projet`.
- `SPEC_PATH`: Path to the input specification file. Default: `data/spec.md`.
- `FUNCTIONAL_MODEL_PATH`: Output path for the generated functional model JSON. Default: `out/functional_model.json`.
- `.env` is loaded at startup via `dotenv`.

### Inputs and Outputs
- Input: a plain-text or Markdown product/feature specification at `SPEC_PATH`.
- Intermediate outputs (under `out/`):
  - `functional_model.json`: Full JSON of inferred functional model.
  - `segments/segment_XX.json`: One JSON file per `FunctionalPackage`.
  - `plans/repoplan_XX.json`: One RepoPlan per segment, with full code for each proposed file.

### How to Run
- Ensure `.env` contains your OpenAI credentials and any overrides for the variables above.
- Place your spec at `SPEC_PATH` (default `data/spec.md`).
- Execute the pipeline:
  - `python -m app.main`
- Optionally, apply generated plans to the filesystem (write project files):
  - Using an external entry point that calls `apply_repo_plans(plans, base_dir)`, or follow the hint printed by `main.py` to run something like:
    - `python -m app.apply_plans --input-dir out/plans` (the write logic is in `tools.py`).

### Design Choices and Constraints
- Strongly typed structured outputs from the LLM reduce parsing errors and guarantee schema compliance.
- The segmentation step encourages modular generation, scaling with the number of business objects.
- Technical checks nudge the generator towards a compilable, idiomatic React 18 + TS setup.
- The generator is conservative on file writes (`create` won’t overwrite existing files; `update` will write or create).

### Limitations and Notes
- The second LLM model is hardcoded to `gpt-4.1-mini`. You may want to expose it via env vars for flexibility.
- `check_compilable_roles` prints warnings to stdout and returns a summary list; it does not automatically repair plans.
- Prompt quality and spec clarity directly impact output quality; ambiguous specs may lead to underspecified plans.
- Tailwind is optional; the validator only enforces basic consistency if Tailwind usage is detected.

### Directory Policy at a Glance
- Required base files:
  - `package.json`, `tsconfig.json`, `vite.config.ts`, `public/index.html`, `src/main.tsx`, `src/App.tsx`.
- Allowed additional directories under `src/`:
  - `components/`, `pages/`, `hooks/`, `lib/`, `styles/`, `types/`, `utils/`.
- Public assets are restricted to `public/index.html` for the generated plan unless explicitly allowed.

### Time & Date
- Documentation generated at: 2025-09-18 07:10 (local time).





## Exemple de commande
$env:PROJECT_NAME = "mon-projet"
$env:SPEC_PATH    = "data/spec.md"
$env:OUTPUT_DIR   = "generated_code"
$env:LOVABLE_BRIEF = "Ajoute uuid, @vitejs/plugin-react; corrige vite.config.mts pour utiliser react(); importe ./styles/tailwind.css dans src/main.tsx; crée src/styles/tailwind.css."
python -m app.main
