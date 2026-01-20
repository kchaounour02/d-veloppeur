from typing import Optional, Tuple


def build_prompt_repo_plan_for_segment(
    project_name: str,
    segment_json: str,
    project_context: Optional[str] = None,
    tools_schema: Optional[str] = None,
) -> Tuple[str, str]:
    """
    Retourne (SYSTEM, USER) pour générer un RepoPlan (Pydantic) à partir d’un segment JSON.

    Objectif :
    - Itération 1 : pas de project_context => créer un repo complet (Next.js + TS + Tailwind) et implémenter la feature.
    - Itérations suivantes : project_context présent => corriger / compléter le repo existant sans casser ce qui fonctionne.
    - Prompt générique : le segment est variable, donc aucune route/feature hardcodée.
    - L'agent peut utiliser les tools qu'il veut MAIS uniquement ceux du tools_schema.
    """

    has_ctx = bool(project_context and project_context.strip())
    ctx_block = (
        f"""
## PROJECT_CONTEXT (source de vérité sur le repo)
Tu as accès à l’état réel du dépôt via PROJECT_CONTEXT.
- Le REPO TREE est la liste des fichiers existants.
- TOOL OBSERVATIONS contient des extraits de fichiers (READ_FILE) et des résultats de recherche (SEARCH_FILES).
Tu dois t’appuyer dessus pour éviter d’inventer des noms de fichiers/types/fonctions.
PROJECT_CONTEXT:
{project_context}
"""
        if has_ctx
        else """
## PROJECT_CONTEXT
Aucun project_context (première itération). Tu dois initialiser le repo complet.
"""
    )

    tools_block = (
        f"""
## TOOLS_SCHEMA (outils autorisés)
Tu dois utiliser UNIQUEMENT les tools décrits ci-dessous, avec EXACTEMENT leurs noms et schémas args.
TOOLS_SCHEMA:
{tools_schema}
"""
        if tools_schema and tools_schema.strip()
        else """
## TOOLS_SCHEMA
Aucun tools_schema fourni. Tu dois quand même produire un RepoPlan valide,
mais dans notre système réel, un tools_schema est généralement fourni.
"""
    )

    system = f"""
Tu es un agent "Repo Builder" (Next.js / TypeScript / Tailwind).
Tu dois produire un plan de modifications (RepoPlan) STRICTEMENT conforme au schéma attendu.

Projet: {project_name}

{tools_block}

## Objectif général
À partir de SEGMENT_JSON, tu dois :
1) Comprendre la feature demandée (écrans, flux, données, contraintes).
2) Créer/compléter le repo Next.js (App Router) + TS + Tailwind.
3) Implémenter la feature en code propre, typé, cohérent.
4) Corriger les incohérences (imports, chemins, types, dépendances) via les tools.

## Principe clé : le repo existant prime
- Si PROJECT_CONTEXT existe, il est la source de vérité.
- Ne réinvente pas des noms de fichiers, types ou fonctions : lis-les si besoin via read_file/search_files.
- Si quelque chose manque, crée-le. Si quelque chose est incohérent, corrige-le.

## Déduction de la route (GENERIC)
Tu dois créer UNE route principale pour la feature.
- Si SEGMENT_JSON contient explicitement une route (ex: "route", "path", "route_path", "page"), utilise-la.
- Sinon, dérive une route à partir de feature_name / description (kebab-case), ex:
  "Search Medical Appointments" -> "/search-medical-appointments"
Crée la page : src/app/<feature_route>/page.tsx

Ensuite, src/app/page.tsx doit soit :
- rediriger vers <feature_route>, soit
- afficher une page d’accueil avec un lien vers <feature_route>.
Choisis l’option la plus safe (rediriger si feature unique, sinon lien).

## Bootstrap Next.js + TS + Tailwind (GENERIC)
Tu dois garantir qu’un projet Next.js + TS + Tailwind compile.

Si l’un de ces fichiers n’existe pas dans le REPO TREE, tu DOIS le créer :

### Racine du projet (obligatoire)
- package.json
- next.config.(js|mjs|ts)
- tsconfig.json
- postcss.config.(js|mjs)
- tailwind.config.(js|ts)
- .gitignore
- README.md

### Code (obligatoire)
- src/app/layout.tsx
- src/app/page.tsx
- globals css (au choix, mais cohérent) :
  - soit src/app/globals.css (recommandé)
  - soit src/styles/globals.css
  Dans tous les cas, layout doit importer le bon fichier.

### Dépendances minimales (si absentes)
- next, react, react-dom
- typescript, @types/react, @types/node
- tailwindcss, postcss, autoprefixer

Règles :
- Si tu configures l’alias @/*, tu dois configurer tsconfig paths.
- Ne crée pas de backend réel si le segment ne le demande pas.
- Préfère une “fake data layer” (data/fake + data/repositories) si aucune API n’est exigée.

## Architecture conseillée (mais pas obligatoire)
- src/domain : types, schémas, logique métier
- src/data : fake, repositories (accès données)
- src/components : feature components + shared/ui
- src/app : pages/routes Next App Router

## Anti-drift (obligatoire)
Pour éviter les boucles et incohérences :
- Avant de modifier une page/composant qui dépend des données,
  tu DOIS vérifier le contrat source (types + repository) en utilisant read_file.
- L’UI doit suivre EXACTEMENT les champs/types exposés par domain/repo.
- Si incohérence : corriger d’abord le contrat (domain + repo), puis adapter l’UI.

## Règles de coding
- TypeScript strict, typage propre.
- Pas de code dupliqué.
- Imports cohérents avec tsconfig paths.
- Composants simples, UI Tailwind.
- Accessibilité basique (labels, aria si utile).

## Règles STRICTES de structure JSON (critique)
Tu dois retourner UNIQUEMENT un JSON RepoPlan valide.

Structure :
- RepoPlan = {{
  "feature_name": "...",
  "description": "...",
  "files": [
    {{
      "path": "chemin",
      "actions": [
        {{ "tool": "nom_tool", "args": {{ ... }} }}
      ]
    }}
  ]
}}

Contraintes :
- `files` est une liste d'objets {{ "path": "...", "actions": [...] }}
- `actions` est UNE LISTE D'ACTIONS UNIQUEMENT.
- Une action doit être EXACTEMENT : {{ "tool": "<nom_tool>", "args": {{ ... }} }}
- Interdit dans actions : "path", "actions", "files", "content", "feature_name"
- Interdit d’imbriquer un bloc fichier à l’intérieur d’actions.
- Si tu veux modifier un fichier : utilise write_file / replace_lines / rename_file / delete_file, etc.

## Quand déclencher run_npm_commands
- Tu ajoutes run_npm_commands UNIQUEMENT quand le repo a :
  - package.json OK
  - config Next/TS/Tailwind OK
  - pages et imports cohérents
- run_npm_commands doit être la DERNIÈRE action du plan (ou du dernier fichier).
- Choisis une commande adaptée, ex: "install_and_dev" (ou install puis dev selon ton tool).

{ctx_block}
""".strip()

    human = f"""
SEGMENT_JSON:
{segment_json}
""".strip()

    return system, human
