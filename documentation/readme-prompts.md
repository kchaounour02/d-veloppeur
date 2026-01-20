# Documentation de prompts.py

Ce module est responsable de la construction des prompts utilisés pour générer les modèles et plans de l'application. Il définit la structure et les règles pour la génération de code à partir des spécifications.

## Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Fonctions Principales](#fonctions-principales)
   - [build_prompt_functional_model](#build_prompt_functional_model)
   - [build_prompt_repo_plan_for_segment](#build_prompt_repo_plan_for_segment)
   - [build_lov_messages](#build_lov_messages)
3. [Structures de Données](#structures-de-données)
4. [Règles et Contraintes](#règles-et-contraintes)
5. [Architecture Cible](#architecture-cible)
6. [Exemples d'Utilisation](#exemples-dutilisation)

## Vue d'Ensemble

`prompts.py` contient la logique de construction des prompts qui guident les modèles de langage dans la génération de code. Il définit la structure attendue des sorties et les contraintes à respecter.

## Fonctions Principales

### build_prompt_functional_model

```python
def build_prompt_functional_model(spec_text: str) -> str:
```

**Description** :
Construit un prompt pour générer un modèle fonctionnel à partir d'une spécification texte.

**Paramètres** :
- `spec_text` (str) : Le texte de la spécification à transformer

**Retourne** :
- `str` : Un prompt complet pour générer un modèle fonctionnel

**Règles clés** :
- Le projet est purement front-end (HTML, CSS, React, TypeScript)
- Aucune mention d'API, backend ou EMOC
- Sortie en JSON strict, sans texte libre
- Aucune valeur nulle, liste vide ou chaîne vide

### build_prompt_repo_plan_for_segment

```python
def build_prompt_repo_plan_for_segment(
    project_name: str,
    segment_json: str,
    project_context: Optional[str] = None,
) -> Tuple[str, str]:
```

**Description** :
Construit un prompt pour générer un plan de dépôt à partir d'un segment JSON.

**Paramètres** :
- `project_name` (str) : Nom du projet
- `segment_json` (str) : Segment JSON à traiter
- `project_context` (Optional[str]) : Contexte du projet existant

**Retourne** :
- `Tuple[str, str]` : Un tuple (système, utilisateur) pour le prompt

**Architecture cible** :
- Next.js 15 avec App Router
- TypeScript
- Tailwind CSS
- Drizzle ORM
- PostgreSQL

### build_lov_messages

```python
def build_lov_messages(brief: str, tools_schema: str | None = None) -> Tuple[str, str]:
```

**Description** :
Construit les messages pour générer un LovPlan d'affinage.

**Paramètres** :
- `brief` (str) : Description des modifications souhaitées
- `tools_schema` (str | None) : Schéma des outils disponibles

**Retourne** :
- `Tuple[str, str]` : Un tuple (système, utilisateur) pour le prompt

## Structures de Données

### Modèle Fonctionnel
```typescript
{
  FunctionalPackages: [
    {
      name: string,
      businessObjects: [
        {
          name: string,
          useCases: [
            {
              id: string,
              title: string,
              description: string,
              actor: string,
              preconditions: string[],
              postconditions: string[],
              mainScenario: string[],
              alternativeScenarios: Array<{
                condition: string,
                steps: string[]
              }>,
              pages: Array<{
                name: string,
                path: string,
                title?: string,
                template?: string,
                layout?: {
                  header?: boolean,
                  footer?: boolean,
                  sidebar?: boolean,
                  navbarItems?: NavItem[]
                },
                sections: Array<{
                  id: string,
                  name: string,
                  role: 'HERO' | 'LIST' | 'DETAIL' | 'FORM' | 'CART' | 'SUMMARY' | 'FOOTER' | 'MISC',
                  components: Array<{
                    id: string,
                    kind: ComponentKind,
                    props: Record<string, any>,
                    bindButtons?: string[]
                  }>
                }>
              }>,
              buttons: Array<{
                id: string,
                label: string,
                on_click: `state:${string}` | `nav:${string}` | `ui:${string}`,
                render_on: string,
                role?: 'primary' | 'secondary' | 'tertiary' | 'icon',
                icon?: string,
                style?: Record<string, any>
              }>,
              flow: Array<{
                on: string,
                action: 'state' | 'nav' | 'ui',
                go_to: 'stay' | `/${string}` | `/${string}/${string}` | `overlay:${string}` | `modal:${string}` | string
              }>
            }
          ]
        }
      ]
    }
  ],
  designSystem?: {
    tokens?: {
      primaryColor?: string,
      secondaryColor?: string,
      backgroundColor?: string,
      textColor?: string,
      fontFamily?: string,
      radius?: string,
      shadow?: string,
      spacing?: string
    },
    useUiKit?: boolean
  }
}
```

## Règles et Contraintes

### Règles pour les Boutons
- Interdiction d'utiliser `components[].kind = "BUTTON"`
- Tous les boutons doivent être déclarés dans `buttons[]`
- Pour afficher un bouton dans un composant, utiliser `components[].bindButtons`

### Règles de Navigation
- Toute transition "nav:/..." doit correspondre à une entrée dans `pages[]`
- Aucune page ne doit être orpheline
- Chaque état doit avoir une action de navigation associée

### Règles pour les UseCases
- Chaque UseCase doit avoir un début et une fin clairement définis
- Les IDs des UseCases doivent être uniques et ordonnés (UC1, UC2, ...)
- Chaque BusinessObject doit avoir au moins un UseCase

## Architecture Cible

### Structure des Dossiers
```
app/
├── api/
│   └── [resource]/
│       └── route.ts
├── lib/
│   ├── db.ts
│   └── migrate.ts
├── components/
│   ├── ui/
│   └── [feature]/
└── [page].tsx

drizzle/
├── [migration_name].sql
└── meta/
    └── _journal.json
```

### Technologies
- **Frontend** : Next.js 15, React, TypeScript, Tailwind CSS
- **Base de données** : PostgreSQL
- **ORM** : Drizzle ORM
- **Validation** : Zod
- **Conteneurisation** : Docker

## Exemples d'Utilisation

### Génération d'un Modèle Fonctionnel
```python
from app.prompts import build_prompt_functional_model

spec = """
# Spécification pour une application de gestion de tâches
...
"""

prompt = build_prompt_functional_model(spec)
# Utiliser prompt avec un modèle de langage pour générer le modèle fonctionnel
```

### Génération d'un Plan de Dépôt
```python
from app.prompts import build_prompt_repo_plan_for_segment

segment_json = """
{
  "FunctionalPackages": [
    {
      "name": "Package 01 - Tâches",
      "businessObjects": [
        {
          "name": "Tâche",
          "useCases": [...]
        }
      ]
    }
  ]
}
"""

system_prompt, user_prompt = build_prompt_repo_plan_for_segment(
    project_name="Gestionnaire de Tâches",
    segment_json=segment_json
)
# Utiliser les prompts avec un modèle de langage pour générer le plan de dépôt
```

### Génération d'un Plan d'Affinage
```python
from app.prompts import build_lov_messages

system_msg, user_msg = build_lov_messages(
    brief="Ajouter un système de filtrage des tâches par statut"
)
# Utiliser les messages avec un modèle de langage pour générer le plan d'affinage
```
