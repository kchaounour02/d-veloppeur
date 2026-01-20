# Documentation de lov_tools.py

Ce module fournit des utilitaires pour effectuer des modifications incrémentielles sur le projet, gérer les dépendances et collecter des instantanés du projet.

## Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Fonctions Principales](#fonctions-principales)
   - [Gestion des Dépendances](#gestion-des-dépendances)
   - [Opérations sur les Fichiers](#opérations-sur-les-fichiers)
   - [Remplacement de Lignes](#remplacement-de-lignes)
   - [Validation des Plans](#validation-des-plans)
   - [Instantanés du Projet](#instantanés-du-projet)
3. [Sécurité](#sécurité)
4. [Exemples d'Utilisation](#exemples-dutilisation)
5. [Notes Techniques](#notes-techniques)

## Vue d'Ensemble

`lov_tools.py` est un module utilitaire conçu pour :

- Gérer les dépendances du projet (npm/yarn)
- Effectuer des opérations atomiques sur les fichiers
- Valider et appliquer des plans de modification incrémentale (LovPlan)
- Créer des instantanés du projet pour analyse
- Générer des résumés automatiques du projet

## Fonctions Principales

### Gestion des Dépendances

#### `_add_dependency(project_root: Path, pkg_spec: str) -> str`
Ajoute ou met à jour une dépendance dans package.json.
- `project_root` : Racine du projet
- `pkg_spec` : Format "nom@version" ou juste "nom"
- Retourne un message de statut

**Règles** :
- Les paquets de `_DEV_PKGS` et `@types/*` vont dans `devDependencies`
- Les alias (`@/...`) et chemins non-scopés sont interdits

### Opérations sur les Fichiers

#### `_write_file(project_root: Path, rel_path: str, content: str) -> str`
Écrit ou met à jour un fichier.
- Vérifie les chemins pour la sécurité
- Crée les répertoires parents si nécessaire
- Normalise les fins de ligne

#### `_rename(project_root: Path, src: str, dst: str) -> str`
Renomme ou déplace un fichier.
- Vérifie que la source existe
- Crée les répertoires parents de destination
- Ignore les fichiers système et lockfiles

#### `_delete(project_root: Path, rel_path: str) -> str`
Supprime un fichier.
- Vérifie l'existence du fichier
- Ignore les fichiers système et lockfiles

### Remplacement de Lignes

#### `_line_replace(project_root: Path, file_path: str, search: str, replace: str, use_regex: bool = False) -> str`
Remplace du texte dans un fichier.
- Supporte le remplacement littéral ou par expression régulière
- Vérifie les modifications avant écriture
- Normalise les fins de ligne

#### `_line_replace_range(project_root: Path, file_path: str, first: int, last: int, replace: str) -> str`
Remplace une plage de lignes spécifique.
- Les numéros de ligne commencent à 1
- Inclusif (les lignes first et last sont incluses)
- Vérifie les limites du fichier

### Validation des Plans

#### `validate_lov_plan_actions(plan: "LovPlan") -> List[Dict[str, Any]]`
Valide les actions d'un LovPlan.
- Vérifie les schémas d'arguments
- Valide les chemins de fichiers
- Vérifie les expressions régulières
- Retourne une liste d'erreurs (vide si valide)

#### `apply_lov_plan(plan: "LovPlan", base_dir: str)`
Applique un plan de modifications incrémentales.
- Gère différents types d'actions (add, write, replace, rename, delete)
- Valide les actions avant application
- Retourne un rapport d'exécution

### Instantanés du Projet

#### `collect_project_snapshot(base_dir: str) -> Dict[str, Any]`
Crée un instantané du projet.
- Capture la structure des fichiers
- Lit le contenu des fichiers clés
- Inclut les métadonnées du projet

#### `make_auto_brief(snap: Dict[str, Any]) -> str`
Génère un résumé automatique du projet.
- Analyse la structure du projet
- Identifie les technologies utilisées
- Détecte les modèles de conception

## Sécurité

1. **Validation des Chemins** :
   - Empêche les accès en dehors du répertoire racine
   - Normalise les chemins pour éviter les attaques par traversée
   - Interdit les chemins absolus

2. **Fichiers Protégés** :
   - Ignore les fichiers système (`.git`, `node_modules`)
   - Bloque les modifications des fichiers de verrouillage (lockfiles)

3. **Validation des Entrées** :
   - Vérifie les expressions régulières avant exécution
   - Valide les schémas JSON
   - Échappe correctement les entrées utilisateur

## Exemples d'Utilisation

### Ajout d'une Dépendance
```python
from pathlib import Path
from app.lov_tools import _add_dependency

# Ajouter une dépendance de production
result = _add_dependency(Path("./mon-projet"), "lodash@latest")
print(result)  # package.json: dependencies -> lodash@latest

# Ajouter une dépendance de développement
result = _add_dependency(Path("./mon-projet"), "@types/node@18")
print(result)  # package.json: devDependencies -> @types/node@18
```

### Écriture de Fichier
```python
from pathlib import Path
from app.lov_tools import _write_file

# Créer un nouveau fichier
result = _write_file(
    Path("./mon-projet"),
    "src/utils/helpers.ts",
    "export function greet(name: string) { return `Hello, ${name}!`; }\n"
)
print(result)  # write src/utils/helpers.ts
```

### Remplacement de Texte
```python
from pathlib import Path
from app.lov_tools import _line_replace

# Remplacer du texte littéral
result = _line_replace(
    Path("./mon-projet"),
    "src/app/page.tsx",
    "<h1>Welcome</h1>",
    "<h1>Bienvenue</h1>"
)
print(result)  # replace in src/app/page.tsx

# Utiliser une expression régulière
result = _line_replace(
    Path("./mon-projet"),
    "src/app/page.tsx",
    r"<h1>(.*?)</h1>",
    r"<h1 className=\"title\\">\1</h1>",
    use_regex=True
)
print(result)  # replace in src/app/page.tsx
```

### Application d'un Plan
```python
from pathlib import Path
from app.lov_tools import apply_lov_plan
from app.structure_pydantic import LovPlan, LovAction

# Créer un plan de modifications
plan = LovPlan(
    actions=[
        LovAction(
            tool="lov-add-dependency",
            args={"package": "lodash@latest"}
        ),
        LovAction(
            tool="lov-write",
            args={
                "file_path": "src/utils/helpers.ts",
                "content": "export const version = '1.0.0';\n"
            }
        )
    ]
)

# Appliquer le plan
results = apply_lov_plan(plan, "./mon-projet")
for r in results:
    print(f"{r['action']}: {r.get('result', '')}")
```

## Notes Techniques

1. **Gestion des Erreurs** :
   - Les fonctions retournent des messages d'erreur détaillés
   - Les exceptions sont capturées et enregistrées
   - Les opérations échouées n'arrêtent pas le traitement

2. **Performances** :
   - Les lectures/écritures sont effectuées de manière séquentielle
   - Les fichiers sont lus en mémoire (attention aux très gros fichiers)
   - Les opérations sont atomiques dans la mesure du possible

3. **Compatibilité** :
   - Compatible avec Python 3.8+
   - Utilise `pathlib` pour la manipulation des chemins
   - Supporte les chemins Windows et Unix

4. **Limitations** :
   - Ne gère pas les fichiers binaires
   - Les opérations sur les répertoires sont limitées
   - La gestion des conflits est basique
