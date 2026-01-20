# Documentation de structure_pydantic.py

Ce module définit tous les modèles Pydantic utilisés pour la validation et la structuration des données dans l'application. Il sert de schéma de données pour l'ensemble du système.

## Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Modèles Principaux](#modèles-principaux)
   - [Modèles de Base](#modèles-de-base)
   - [Modèles d'UI](#modèles-dui)
   - [Modèles de Données](#modèles-de-données)
   - [Plans d'Exécution](#plans-dexécution)
3. [Types et Constantes](#types-et-constantes)
4. [Validateurs Personnalisés](#validateurs-personnalisés)
5. [Relations entre Modèles](#relations-entre-modèles)
6. [Exemples d'Utilisation](#exemples-dutilisation)

## Vue d'Ensemble

`structure_pydantic.py` contient la définition de tous les modèles de données utilisés dans l'application, organisés en plusieurs catégories :

- Modèles de base pour les scénarios et le design system
- Modèles d'interface utilisateur (pages, sections, composants)
- Modèles métier (use cases, objets métier)
- Plans d'exécution (RepoPlan, LovPlan)

## Modèles Principaux

### Modèles de Base

#### `AlternativeScenario`
Représente un scénario alternatif avec une condition et des étapes.
- `condition` (str) : Condition déclenchant ce scénario
- `steps` (List[str]) : Liste des étapes du scénario

#### `DesignTokens`
Définit les tokens de design pour la personnalisation de l'interface.
- `primaryColor`, `secondaryColor`, etc. : Variables de style

#### `DesignSystem`
Système de design global de l'application.
- `tokens` (DesignTokens) : Variables de style
- `useUiKit` (bool) : Active l'utilisation d'une bibliothèque UI

### Modèles d'UI

#### `NavItem`
Élément de navigation dans la barre de navigation.
- `id` (str) : Identifiant unique
- `label` (str) : Texte affiché
- `on_click` (str) : Action au clic

#### `Page`
Représente une page ou une surface de l'application.
- `name` (str) : Nom de la page
- `path` (str) : Chemin d'accès
- `sections` (List[Section]) : Sections composant la page

#### `Component`
Composant d'interface utilisateur réutilisable.
- `id` (str) : Identifiant unique
- `kind` (ComponentKind) : Type de composant
- `props` (Dict[str, Any]) : Propriétés du composant
- `bindButtons` (List[str]) : Boutons associés

### Modèles de Données

#### `UseCase`
Représente un cas d'utilisation du système.
- `id` (str) : Identifiant unique
- `title` (str) : Titre du cas d'utilisation
- `pages` (List[Page]) : Pages impliquées
- `buttons` (List[Button]) : Boutons disponibles
- `flow` (List[FlowStep]) : Flux de navigation

#### `BusinessObject`
Objet métier principal.
- `name` (str) : Nom de l'objet
- `useCases` (List[UseCase]) : Cas d'utilisation associés

#### `FunctionalPackage`
Regroupement logique d'objets métier.
- `name` (str) : Nom du package
- `businessObjects` (List[BusinessObject]) : Objets métier inclus

### Plans d'Exécution

#### `RepoAction`
Action à effectuer sur un fichier.
- `path` (str) : Chemin du fichier
- `action` (str) : "create" ou "update"
- `content` (str) : Contenu du fichier

#### `RepoPlan`
Plan complet de génération de code.
- `project` (str) : Nom du projet
- `files` (List[RepoAction]) : Fichiers à créer/mettre à jour

#### `LovPlan`
Plan d'affinage pour modifications incrémentielles.
- `actions` (List[LovAction]) : Actions à effectuer

## Types et Constantes

### `ComponentKind`
Type énuméré des types de composants disponibles :
```python
ComponentKind = Literal[
    "TEXT", "IMAGE", "ICON", "CARD", "LIST", "GRID",
    "BADGE", "PRICE", "QUANTITY_STEPPER",
    "FORM", "INPUT", "SELECT", "TEXTAREA",
    "TABLE", "TABS", "ALERT", "BANNER", "TOAST", "DIVIDER", "CUSTOM"
]
```

### `SectionRole`
Rôle d'une section dans la page :
```python
SectionRole = Literal["HERO", "LIST", "DETAIL", "FORM", "CART", "SUMMARY", "FOOTER", "MISC"]
```

## Relations entre Modèles

```mermaid
graph TD
    FunctionalModel --> FunctionalPackage
    FunctionalPackage --> BusinessObject
    BusinessObject --> UseCase
    UseCase --> Page
    UseCase --> Button
    UseCase --> FlowStep
    Page --> Section
    Section --> Component
    Component --> Button
    FlowStep --> Button
    
    classDef model fill:#f9f,stroke:#333,stroke-width:2px;
    classDef ui fill:#9cf,stroke:#333,stroke-width:2px;
    classDef base fill:#9f9,stroke:#333,stroke-width:2px;
    
    class FunctionalModel,FunctionalPackage,BusinessObject,UseCase model;
    class Page,Section,Component,Button,FlowStep ui;
    class DesignSystem,DesignTokens,AlternativeScenario base;
```

## Exemples d'Utilisation

### Création d'un Modèle Fonctionnel
```python
# Création d'un use case simple
use_case = UseCase(
    id="UC1",
    title="Créer une tâche",
    description="Permet à l'utilisateur de créer une nouvelle tâche",
    pages=[
        Page(
            name="Liste des tâches",
            path="/taches",
            sections=[
                Section(
                    id="task-list",
                    name="Liste",
                    role="LIST",
                    components=[
                        Component(
                            id="add-button",
                            kind="BUTTON",
                            props={"label": "Ajouter une tâche"},
                            bindButtons=["show-add-form"]
                        )
                    ]
                )
            ]
        )
    ],
    buttons=[
        Button(
            id="show-add-form",
            label="Ajouter une tâche",
            on_click="nav:/taches/nouvelle",
            render_on="/taches"
        )
    ]
)

# Création d'un objet métier
business_object = BusinessObject(
    name="Tâche",
    useCases=[use_case]
)

# Création d'un package fonctionnel
functional_package = FunctionalPackage(
    name="Gestion des tâches",
    businessObjects=[business_object]
)

# Création du modèle fonctionnel complet
functional_model = FunctionalModel(
    FunctionalPackages=[functional_package],
    designSystem=DesignSystem(
        useUiKit=True,
        tokens=DesignTokens(
            primaryColor="#007bff",
            fontFamily="Arial, sans-serif"
        )
    )
)
```

### Création d'un Plan de Dépôt
```python
# Création d'actions pour le dépôt
actions = [
    RepoAction(
        path="app/page.tsx",
        action="create",
        description="Page d'accueil",
        content="export default function Home() { return <div>Bienvenue</div> }"
    )
]

# Création du plan
repo_plan = RepoPlan(
    project="Mon Projet",
    files=actions
)
```

## Notes Importantes

1. **Validation** : Tous les modèles utilisent la validation Pydantic pour s'assurer de l'intégrité des données.
2. **Immutabilité** : Les modèles sont immuables par défaut pour éviter les modifications accidentelles.
3. **Sérialisation** : Tous les modèles peuvent être facilement sérialisés en JSON avec `.model_dump_json()`.
4. **Rétrocompatibilité** : Les champs optionnels sont marqués avec `Optional` et ont une valeur par défaut appropriée.
