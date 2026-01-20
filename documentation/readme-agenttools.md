# Documentation des Outils de l'Agent (Agent Tools)

Ce document détaille les différents outils disponibles dans `Agent Tools.json` et explique comment ils sont utilisés dans le projet.

## Table des Matières

1. [lov-add-dependency](#lov-add-dependency)
2. [lov-search-files](#lov-search-files)
3. [lov-write](#lov-write)
4. [lov-line-replace](#lov-line-replace)
5. [lov-download-to-repo](#lov-download-to-repo)
6. [lov-fetch-website](#lov-fetch-website)
7. [lov-view](#lov-view)
8. [lov-read-console-logs](#lov-read-console-logs)
9. [lov-read-network-requests](#lov-read-network-requests)
10. [lov-remove-dependency](#lov-remove-dependency)
11. [lov-rename](#lov-rename)
12. [lov-delete](#lov-delete)
13. [generate_image](#generate_image)
14. [edit_image](#edit_image)
15. [web_search](#web_search)
16. [read_project_analytics](#read_project_analytics)

---

## lov-add-dependency

**Description** : Ajoute une dépendance au projet.

**Utilisation** :
```json
{
  "package": "nom-du-paquet@version"
}
```

**Exemple** :
```json
{
  "package": "lodash@latest"
}
```

**Où est-il utilisé ?**
- Dans `lov_tools.py` via la fonction `_add_dependency`
- Appelé lors de l'application d'un plan d'affinage (LovPlan) pour ajouter des dépendances nécessaires

---

## lov-search-files

**Description** : Effectue une recherche par expression régulière dans les fichiers du projet.

**Paramètres** :
- `query` : Motif de recherche (regex)
- `include_pattern` : Filtre des fichiers à inclure (glob)
- `exclude_pattern` : Filtre des fichiers à exclure (glob)
- `case_sensitive` : Sensibilité à la casse (par défaut: false)

**Exemple** :
```json
{
  "query": "useEffect\(",
  "include_pattern": "src/**/*.tsx",
  "exclude_pattern": "**/*.test.tsx",
  "case_sensitive": false
}
```

---

## lov-write

**Description** : Écrit ou écrase le contenu d'un fichier.

**Règles importantes** :
- À utiliser principalement pour créer de nouveaux fichiers
- Pour les modifications, préférer `lov-line-replace`
- Utiliser `// ... keep existing code` pour les sections non modifiées

**Paramètres** :
- `file_path` : Chemin du fichier
- `content` : Contenu à écrire

**Exemple** :
```json
{
  "file_path": "src/components/Button.tsx",
  "content": "import React from 'react';\n\nexport const Button = () => {\n  return <button>Click me</button>;\n};"
}
```

---

## lov-line-replace

**Description** : Remplace du contenu dans un fichier en spécifiant les numéros de ligne.

**Paramètres** :
- `file_path` : Chemin du fichier
- `search` : Contenu à rechercher
- `replace` : Nouveau contenu
- `first_replaced_line` : Première ligne à remplacer (1-indexé)
- `last_replaced_line` : Dernière ligne à remplacer (1-indexé)

**Utilisation recommandée** :
- Pour les modifications dans des fichiers existants
- Utiliser des ellipses (...) pour les grands blocs
- Toujours spécifier les numéros de ligne exacts

**Exemple** :
```json
{
  "file_path": "src/App.tsx",
  "search": "const App = () => {\n  return <div>Old content</div>;
};",
  "replace": "const App = () => {\n  return <div>New content</div>;\n};",
  "first_replaced_line": 1,
  "last_replaced_line": 3
}
```

---

## lov-download-to-repo

**Description** : Télécharge un fichier depuis une URL et l'enregistre dans le dépôt.

**Paramètres** :
- `source_url` : URL du fichier à télécharger
- `target_path` : Chemin de destination dans le dépôt

**Exemple** :
```json
{
  "source_url": "https://example.com/logo.png",
  "target_path": "public/images/logo.png"
}
```

---

## lov-fetch-website

**Description** : Récupère le contenu d'un site web et le convertit dans différents formats.

**Paramètres** :
- `url` : URL du site web
- `formats` : Formats de sortie (markdown, html, screenshot)

**Exemple** :
```json
{
  "url": "https://example.com",
  "formats": "markdown,screenshot"
}
```

---

## lov-view

**Description** : Affiche le contenu d'un fichier.

**Paramètres** :
- `file_path` : Chemin du fichier
- `lines` : Plage de lignes à afficher (optionnel)

**Exemple** :
```json
{
  "file_path": "src/App.tsx",
  "lines": "1-50"
}
```

---

## lov-read-console-logs

**Description** : Affiche les logs de la console.

**Paramètres** :
- `search` : Terme de recherche dans les logs

**Exemple** :
```json
{
  "search": "error"
}
```

---

## lov-read-network-requests

**Description** : Affiche les requêtes réseau récentes.

**Paramètres** :
- `search` : Terme de recherche dans les requêtes

**Exemple** :
```json
{
  "search": "api/users"
}
```

---

## lov-remove-dependency

**Description** : Supprime une dépendance du projet.

**Paramètres** :
- `package` : Nom du paquet à supprimer

**Exemple** :
```json
{
  "package": "lodash"
}
```

---

## lov-rename

**Description** : Renomme un fichier.

**Paramètres** :
- `original_file_path` : Ancien chemin du fichier
- `new_file_path` : Nouveau chemin du fichier

**Exemple** :
```json
{
  "original_file_path": "src/old-name.tsx",
  "new_file_path": "src/new-name.tsx"
}
```

---

## lov-delete

**Description** : Supprime un fichier.

**Paramètres** :
- `file_path` : Chemin du fichier à supprimer

**Exemple** :
```json
{
  "file_path": "src/unused-file.ts"
}
```

---

## generate_image

**Description** : Génère une image à partir d'un texte descriptif.

**Paramètres** :
- `prompt` : Description de l'image
- `target_path` : Chemin de sauvegarde
- `width` : Largeur (512-1920)
- `height` : Hauteur (512-1920)
- `model` : Modèle à utiliser (flux.schnell ou flux.dev)

**Exemple** :
```json
{
  "prompt": "Un paysage de montagne au coucher du soleil",
  "target_path": "src/assets/landscape.jpg",
  "width": 1024,
  "height": 768,
  "model": "flux.schnell"
}
```

---

## edit_image

**Description** : Modifie ou fusionne des images existantes.

**Paramètres** :
- `image_paths` : Tableau des chemins des images
- `prompt` : Description des modifications
- `target_path` : Chemin de sauvegarde
- `strength` : Intensité des modifications (0.0-1.0)

**Exemple** :
```json
{
  "image_paths": ["src/assets/photo1.jpg", "src/assets/photo2.jpg"],
  "prompt": "Fusionner ces deux images en un paysage",
  "target_path": "src/assets/merged.jpg",
  "strength": 0.7
}
```

---

## web_search

**Description** : Effectue une recherche web.

**Paramètres** :
- `query` : Termes de recherche
- `category` : Catégorie (optionnel)
- `numResults` : Nombre de résultats
- `links` : Nombre de liens à retourner
- `imageLinks` : Nombre de liens d'images à retourner

**Exemple** :
```json
{
  "query": "react hooks tutorial",
  "category": "github",
  "numResults": 5
}
```

---

## read_project_analytics

**Description** : Récupère les analyses du projet.

**Paramètres** :
- `startdate` : Date de début (format YYYY-MM-DD)
- `enddate` : Date de fin (format YYYY-MM-DD)
- `granularity` : Granularité ("hourly" ou "daily")

**Exemple** :
```json
{
  "startdate": "2023-01-01",
  "enddate": "2023-01-31",
  "granularity": "daily"
}
```

---

## Comment ces outils sont utilisés dans le projet

Ces outils sont principalement utilisés dans les fichiers suivants :

1. **lov_tools.py** : Implémente la logique de base des outils
   - `_add_dependency` : Gère l'ajout de dépendances
   - `_write_file` : Gère l'écriture de fichiers
   - `_line_replace` : Gère le remplacement de lignes
   - etc.

2. **generator.py** : Utilise ces outils pour générer du code
   - `generate_lov_plan` : Génère un plan d'actions utilisant ces outils

3. **main.py** : Orchestre l'exécution des outils
   - Applique les plans générés en utilisant ces outils

Ces outils forment une API puissante qui permet de manipuler le code source de manière sûre et prévisible, tout en maintenant une trace des modifications effectuées.
