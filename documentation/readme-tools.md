# Documentation de tools.py

Ce module fournit des fonctions utilitaires pour la manipulation des fichiers, le chargement de données, et la validation du code généré.

## Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Fonctions Principales](#fonctions-principales)
   - [Lecture de Fichiers](#lecture-de-fichiers)
   - [Gestion des Règles](#gestion-des-règles)
   - [Traitement des Modèles Fonctionnels](#traitement-des-modèles-fonctionnels)
   - [Application des Plans de Dépôt](#application-des-plans-de-dépôt)
   - [Validation du Code](#validation-du-code)
3. [Exemples d'Utilisation](#exemples-dutilisation)
4. [Notes Techniques](#notes-techniques)

## Vue d'Ensemble

`tools.py` est un module utilitaire qui fournit des fonctions pour :

- Lire et écrire des fichiers texte et JSON
- Charger et traiter des règles de validation
- Découper des modèles fonctionnels en segments
- Appliquer des plans de dépôt (création/mise à jour de fichiers)
- Valider la conformité du code généré

## Fonctions Principales

### Lecture de Fichiers

#### `read_text(path: str) -> str`
Lit un fichier texte en UTF-8.
- `path` : Chemin vers le fichier
- Retourne le contenu du fichier sous forme de chaîne

#### `load_json(path: str) -> Dict[str, Any]`
Charge un fichier JSON.
- `path` : Chemin vers le fichier JSON
- Retourne un dictionnaire Python

### Gestion des Règles

#### `load_rules_text(path: Optional[str] = None) -> str`
Charge un fichier de règles (par défaut 'Agent Tools.json' ou 'RulesCodeTools.json').
- `path` : Chemin personnalisé vers le fichier de règles
- Retourne les règles formatées par priorité (must -> should -> could)

### Traitement des Modèles Fonctionnels

#### `split_by_functional_packages(json_data: Dict[str, Any]) -> List[Dict[str, Any]]`
Découpe un modèle fonctionnel en segments (un par FunctionalPackage).
- `json_data` : Données JSON du modèle fonctionnel
- Retourne une liste de segments

#### `split_by_functional_packages_text(json_data: Dict[str, Any]) -> List[str]`
Version texte de la fonction précédente.
- Retourne des chaînes JSON formatées

### Application des Plans de Dépôt

#### `apply_repo_plan(plan: RepoPlan, base_dir: str) -> List[str]`
Applique un plan de dépôt (création/mise à jour de fichiers).
- `plan` : Objet RepoPlan contenant les actions à effectuer
- `base_dir` : Répertoire de base pour les chemins relatifs
- Retourne la liste des chemins des fichiers modifiés

#### `apply_repo_plans(plans: List[RepoPlan], base_dir: str) -> List[str]`
Applique plusieurs plans de dépôt.
- `plans` : Liste d'objets RepoPlan
- `base_dir` : Répertoire de base
- Retourne la liste des chemins des fichiers modifiés (sans doublons)

### Validation du Code

#### `check_compilable_roles(plan) -> List[str]`
Vérifie la conformité technique du code généré.
- `plan` : Plan de dépôt à vérifier
- Retourne une liste des rôles manquants ou problématiques

#### `apply_plan_file(plan_path: str, base_dir: str) -> List[str]`
Charge et applique un plan de dépôt depuis un fichier.
- `plan_path` : Chemin vers le fichier du plan
- `base_dir` : Répertoire de base
- Retourne la liste des chemins des fichiers modifiés

#### `apply_plans_in_dir(input_dir: str, base_dir: str) -> List[str]`
Applique tous les plans de dépôt d'un répertoire.
- `input_dir` : Répertoire contenant les fichiers de plan
- `base_dir` : Répertoire de destination
- Retourne la liste des chemins des fichiers modifiés

#### `get_essential_files_content(project_root: Path) -> Dict[str, str]`
Collecte le contenu des fichiers essentiels du projet.
- `project_root` : Racine du projet
- Retourne un dictionnaire des chemins et contenus

## Exemples d'Utilisation

### Lecture de Fichiers
```python
# Lire un fichier texte
content = read_text("chemin/vers/fichier.txt")

# Charger un fichier JSON
data = load_json("chemin/vers/config.json"n```

### Découpage d'un Modèle Fonctionnel
```python
# Charger un modèle fonctionnel
with open("modele_fonctionnel.json", "r", encoding="utf-8") as f:
    model = json.load(f)

# Découper en segments
segments = split_by_functional_packages(model)

# Afficher le premier segment
print(json.dumps(segments[0], indent=2, ensure_ascii=False))
```

### Application d'un Plan de Dépôt
```python
from pathlib import Path
from app.structure_pydantic import RepoPlan, RepoAction

# Créer un plan de test
plan = RepoPlan(
    project="mon-projet",
    files=[
        RepoAction(
            path="src/index.ts",
            action="create",
            description="Fichier d'entrée principal",
            content="console.log('Hello, World!');\n"
        )
    ]
)

# Appliquer le plan
try:
    written_files = apply_repo_plan(plan, "./mon-projet")
    print(f"Fichiers modifiés : {written_files}")
except Exception as e:
    print(f"Erreur : {e}")
```

### Validation du Code
```python
# Vérifier la conformité d'un plan
missing_roles = check_compilable_roles(plan)
if missing_roles:
    print("Éléments manquants :")
    for role in missing_roles:
        print(f"- {role}")
else:
    print("Le code est conforme aux exigences.")
```

## Notes Techniques

1. **Gestion des Chemins** :
   - Tous les chemins sont normalisés pour fonctionner sur tous les systèmes d'exploitation
   - Les chemins relatifs sont résolus par rapport au répertoire de base fourni

2. **Sécurité** :
   - Vérification des chemins pour éviter les attaques par traversée de répertoire
   - Les fichiers système et les lockfiles sont ignorés

3. **Gestion des Erreurs** :
   - Les fonctions essaient de gérer les erreurs de manière élégante
   - Les exceptions sont généralement capturées et enregistrées

4. **Performance** :
   - Les opérations de lecture/écriture sont effectuées de manière séquentielle
   - Les fichiers sont lus et écrits en UTF-8

5. **Compatibilité** :
   - Compatible avec Python 3.8+
   - Dépend de la bibliothèque `pathlib` pour la manipulation des chemins
