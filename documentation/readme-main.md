# Documentation de main.py

Ce module est le point d'entrée principal de l'application. Il orchestre le processus complet de génération de code à partir d'une spécification.

## Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Fonctionnalités Principales](#fonctionnalités-principales)
3. [Flux d'Exécution](#flux-dexécution)
4. [Configuration](#configuration)
5. [Fonctions d'Aide](#fonctions-daide)
6. [Gestion des Erreurs](#gestion-des-erreurs)
7. [Exemples d'Utilisation](#exemples-dutilisation)
8. [Notes Techniques](#notes-techniques)

## Vue d'Ensemble

`main.py` est le module principal qui orchestre le processus de génération de code. Il :

1. Charge la spécification du projet
2. Génère un modèle fonctionnel à partir de la spécification
3. Découpe le modèle en segments logiques
4. Génère et applique des plans de dépôt pour chaque segment
5. Effectue des validations et des contrôles de qualité
6. Gère les dépendances et la configuration du projet

## Fonctionnalités Principales

### 1. Chargement de la Configuration
- Charge les variables d'environnement depuis `.env`
- Définit les chemins par défaut pour les entrées/sorties
- Configure le nom du projet

### 2. Génération du Modèle Fonctionnel
- Lit le fichier de spécification
- Génère un modèle fonctionnel structuré
- Sauvegarde le modèle au format JSON

### 3. Découpage en Segments
- Divise le modèle fonctionnel en segments logiques
- Crée des fichiers JSON pour chaque segment
- Prépare le contexte pour la génération de code

### 4. Génération des Plans de Dépôt
- Pour chaque segment :
  - Prépare le contexte du projet
  - Génère un plan de dépôt (fichiers à créer/modifier)
  - Valide la structure générée
  - Applique les modifications

### 5. Validation et Contrôle Qualité
- Vérifie la conformité du code généré
- Détecte les rôles manquants
- Génère des rapports d'audit

## Flux d'Exécution

```mermaid
graph TD
    A[Démarrage] --> B[Charger la configuration]
    B --> C[Lire la spécification]
    C --> D[Générer le modèle fonctionnel]
    D --> E[Sauvegarder le modèle]
    E --> F[Découper en segments]
    F --> G{Pour chaque segment}
    G --> H[Générer le plan de dépôt]
    H --> I[Valider le plan]
    I --> J[Appliquer les modifications]
    J --> K[Vérifier la qualité]
    K --> L{Segment suivant?}
    L -->|Oui| G
    L -->|Non| M[Générer le rapport final]
    M --> N[Terminer]
```

## Configuration

### Variables d'Environnement

| Variable | Description | Valeur par Défaut |
|----------|-------------|-------------------|
| `PROJECT_NAME` | Nom du projet | `"mon-projet"` |
| `SPEC_PATH` | Chemin vers le fichier de spécification | `"data/spec.md"` |
| `OUTPUT_DIR` | Répertoire de sortie pour le code généré | `"generated_code"` |
| `FUNCTIONAL_MODEL_PATH` | Chemin de sortie pour le modèle fonctionnel | `"out/functional_model.json"` |

### Structure des Répertoires

```
.
├── data/
│   └── spec.md          # Spécification du projet
├── out/
│   ├── functional_model.json  # Modèle fonctionnel généré
│   ├── segments/        # Segments du modèle
│   └── plans/           # Plans de dépôt générés
└── generated_code/      # Code généré
```

## Fonctions d'Aide

### `main()`
Fonction principale qui orchestre tout le processus de génération.

### `load_rules_text(path: str = None) -> str`
Charge le texte des règles à partir d'un fichier.

### `split_by_functional_packages_text(json_data: dict) -> List[str]`
Découpe un modèle fonctionnel en segments texte.

### `check_compilable_roles(plan) -> List[str]`
Vérifie les rôles manquants dans un plan.

## Gestion des Erreurs

Le module gère les erreurs à plusieurs niveaux :

1. **Validation des Entrées** : Vérification des chemins et des formats
2. **Gestion des Fichiers** : Création sécurisée des répertoires
3. **Validation des Modèles** : Vérification de la conformité des modèles générés
4. **Journalisation** : Messages d'erreur détaillés pour le débogage

## Exemples d'Utilisation

### Exécution de Base

```python
# Exécuter le script principal
if __name__ == "__main__":
    main()
```

### Configuration Personnalisée

```python
# Exemple de configuration personnalisée
import os
os.environ["PROJECT_NAME"] = "mon-projet-personnalise"
os.environ["SPEC_PATH"] = "chemin/vers/ma/spec.md"
os.environ["OUTPUT_DIR"] = "mon_code_genere"

from app.main import main
main()
```

### Intégration avec d'Autres Modules

```python
from app.main import main
from app.tools import load_rules_text
from app.generator import generate_functional_model

# Charger la spécification
with open("data/spec.md", "r", encoding="utf-8") as f:
    spec_text = f.read()

# Générer le modèle fonctionnel
fm = generate_functional_model(spec_text)

# Sauvegarder le modèle
with open("out/functional_model.json", "w", encoding="utf-8") as f:
    f.write(fm.model_dump_json(indent=2))

# Exécuter le processus complet
main()
```

## Notes Techniques

1. **Dépendances** :
   - Python 3.8+
   - Bibliothèques : pydantic, python-dotenv, etc.

2. **Performances** :
   - Le traitement est principalement limité par les appels aux modèles de langage
   - La lecture/écriture des fichiers est effectuée de manière séquentielle

3. **Sécurité** :
   - Validation des chemins pour éviter les attaques par traversée de répertoire
   - Gestion sécurisée des entrées utilisateur

4. **Évolutivité** :
   - Le code est conçu pour être modulaire
   - Les différentes étapes du processus peuvent être surchargées ou étendues

5. **Journalisation** :
   - Les messages de journalisation sont affichés sur la sortie standard
   - Les erreurs critiques sont signalées de manière claire

6. **Tests** :
   - Des tests unitaires sont recommandés pour les fonctions critiques
   - Les entrées/sorties des modèles doivent être validées

7. **Maintenance** :
   - Le code est documenté avec des docstrings
   - Les types sont annotés pour une meilleure maintenabilité
