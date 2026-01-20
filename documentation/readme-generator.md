# Documentation de generator.py

Ce fichier est responsable de la génération des modèles et plans en utilisant l'API OpenAI. Il fournit des fonctions pour générer des modèles fonctionnels, des plans de dépôt et des plans d'affinage.

## Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Fonctions Principales](#fonctions-principales)
   - [generate_functional_model](#generate_functional_model)
   - [generate_repo_plan](#generate_repo_plan)
   - [generate_lov_plan](#generate_lov_plan)
   - [_read_agent_tools](#_read_agent_tools)
3. [Configuration](#configuration)
4. [Flux d'Exécution](#flux-dexécution)
5. [Dépendances](#dépendances)

## Vue d'Ensemble

`generator.py` est un module clé qui agit comme une couche d'abstraction entre les modèles de langage (LLM) et le reste de l'application. Il est responsable de :

- La configuration du client OpenAI
- La génération de modèles fonctionnels à partir de prompts
- La création de plans de dépôt structurés
- La génération de plans d'affinage (LovPlan)

## Fonctions Principales

### generate_functional_model

```python
def generate_functional_model(prompt: str) -> FunctionalModel:
```

**Description** : 
Configure le modèle de langage pour retourner une sortie structurée conforme au modèle Pydantic `FunctionalModel`.

**Paramètres** :
- `prompt` (str) : Le prompt à envoyer au modèle de langage

**Retourne** :
- `FunctionalModel` : Un modèle fonctionnel structuré

**Exemple d'utilisation** :
```python
prompt = "Génère un modèle pour un système de gestion de tâches..."
model = generate_functional_model(prompt)
```

### generate_repo_plan

```python
def generate_repo_plan(system_text: str, user_text: str) -> RepoPlan:
```

**Description** :
Génère un plan de dépôt structuré en utilisant un message système et un message utilisateur.

**Paramètres** :
- `system_text` (str) : Instructions système pour le modèle
- `user_text` (str) : Instructions utilisateur détaillées

**Retourne** :
- `RepoPlan` : Un plan de dépôt structuré

**Exemple d'utilisation** :
```python
system = "Tu es un expert en génération de code..."
user = "Génère une structure pour une application React..."
plan = generate_repo_plan(system, user)
```

### generate_lov_plan

```python
def generate_lov_plan(brief: str) -> LovPlan:
```

**Description** :
Génère un plan d'affinage (LovPlan) à partir d'un bref descriptif.

**Paramètres** :
- `brief` (str) : Description des modifications souhaitées

**Retourne** :
- `LovPlan` : Un plan d'affinage structuré

**Exemple d'utilisation** :
```python
brief = "Ajoute un système d'authentification avec JWT"
lov_plan = generate_lov_plan(brief)
```

### _read_agent_tools

```python
def _read_agent_tools() -> str | None:
```

**Description** :
Fonction utilitaire pour charger le catalogue d'outils depuis un fichier JSON.

**Retourne** :
- `str | None` : Le contenu du fichier d'outils ou None si non trouvé

**Emplacements vérifiés** :
1. Chemin spécifié par la variable d'environnement `AGENT_TOOLS_PATH`
2. `app/agent_tools.json`
3. `app/Agent Tools.json`
4. `./agent_tools.json`
5. `./Agent Tools.json`

## Configuration

Le module utilise les variables d'environnement suivantes :

- `OPENAI_MODEL` : Modèle OpenAI à utiliser (par défaut : "gpt-4o-mini")
- `AGENT_TOOLS_PATH` : Chemin personnalisé vers le fichier d'outils (optionnel)

## Flux d'Exécution

1. **Initialisation** :
   - Chargement des variables d'environnement avec `load_dotenv()`
   - Configuration du client OpenAI avec les paramètres par défaut

2. **Génération de Modèle** :
   - Appel à `generate_functional_model` avec un prompt
   - Le modèle retourne une structure `FunctionalModel`

3. **Génération de Plan** :
   - Appel à `generate_repo_plan` avec des messages système et utilisateur
   - Le modèle retourne un `RepoPlan` structuré

4. **Génération de Plan d'Affinage** :
   - Appel à `generate_lov_plan` avec un bref descriptif
   - Le modèle retourne un `LovPlan` structuré

## Dépendances

- `langchain_openai` : Pour l'intégration avec l'API OpenAI
- `langchain_core.messages` : Pour la gestion des messages système/utilisateur
- `pydantic` : Pour la validation des modèles de données
- `python-dotenv` : Pour le chargement des variables d'environnement

## Exemple Complet

```python
from app.generator import generate_functional_model, generate_repo_plan

# Générer un modèle fonctionnel
functional_model = generate_functional_model("Décris un système de gestion de tâches...")

# Générer un plan de dépôt
system_msg = "Tu es un expert en architecture logicielle..."
user_msg = "Crée une structure pour une application de gestion de tâches..."
repo_plan = generate_repo_plan(system_msg, user_msg)

# Générer un plan d'affinage
lov_plan = generate_lov_plan("Ajoute l'authentification utilisateur")
```

## Bonnes Pratiques

1. **Gestion des Erreurs** : Toujours gérer les erreurs potentielles lors des appels API
2. **Validation** : Valider les entrées avant de les envoyer au modèle
3. **Sécurité** : Ne pas exposer les clés API dans le code source
4. **Performance** : Utiliser des appels asynchrones pour les opérations longues
5. **Journalisation** : Logger les appels importants pour le débogage
