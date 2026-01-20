# 🔍 Problèmes Détectés dans le Code Généré et Corrections Appliquées

## 📊 Vue d'ensemble

**Fichiers analysés** : 10 fichiers générés  
**Problèmes critiques détectés** : 6  
**Corrections appliquées au prompt** : ✅ Complètes

---

## 🔴 PROBLÈME #1 : Migrations SQL Contradictoires (CRITIQUE)

### Symptôme
Les plans successifs créent des migrations qui **redéfinissent la même table** avec des structures incompatibles.

### Détails

**Plan 1 → 0001_init.sql** (non présent dans les fichiers, mais mentionné dans les logs)
```sql
CREATE TABLE IF NOT EXISTS restaurants (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  address TEXT NOT NULL,
  phone VARCHAR(50) NOT NULL,
  email VARCHAR(255) NOT NULL
);
```

**Plan 2 → 0001_init.sql** (écrase le précédent !)
```sql
CREATE TABLE IF NOT EXISTS restaurants (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),  -- ❌ Type changé !
  name VARCHAR(255) NOT NULL,
  cuisine VARCHAR(255) NOT NULL,                  -- ❌ Colonnes différentes !
  location VARCHAR(255) NOT NULL,
  image_url VARCHAR(1024),
  rating NUMERIC(2,1),
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);
```

**Plan 3 → 0002_menu_init.sql** (redéfinit encore la table !)
```sql
CREATE TABLE IF NOT EXISTS restaurants (
  id SERIAL PRIMARY KEY,                          -- ❌ Re-changé en SERIAL !
  name VARCHAR(255) NOT NULL,
  type VARCHAR(255) NOT NULL,                     -- ❌ Encore d'autres colonnes !
  image_url VARCHAR(1024) NOT NULL,
  description TEXT NOT NULL
);
```

### Impact
- ❌ Migrations incohérentes
- ❌ Perte de données entre migrations
- ❌ Erreurs PostgreSQL si appliquées séquentiellement
- ❌ Schéma final ne correspond à aucune migration

### ✅ Correction Appliquée (lignes 188-195 du prompt)

```python
- INTERDIT : Redéfinir une table existante avec une structure différente (vérifier le Project Context).
- FOREIGN KEYS : Utiliser `integer('column').references(() => table.id)`, JAMAIS `serial()` pour une FK.
- ⚠️ INTERDIT : Créer une migration qui redéfinit une table existante avec une structure différente.
- Si une table existe déjà (Project Context), utiliser ALTER TABLE pour ajouter/modifier des colonnes.
- Numérotation stricte : 0001, 0002, 0003... (vérifier le dernier numéro dans Project Context).
```

**Lignes 337-340** :
```python
"   • Vérifier le Project Context pour connaître les tables existantes et leur structure.\n"
"   • Si une table existe, utiliser ALTER TABLE dans une nouvelle migration, pas CREATE TABLE.\n"
"   • Numéroter les migrations en séquence (0001, 0002, 0003...).\n"
```

---

## 🔴 PROBLÈME #2 : Syntaxe Drizzle ORM Incorrecte (CRITIQUE)

### Symptôme
Utilisation de la méthode `.get()` qui n'existe pas dans Drizzle ORM.

### Fichier
`app/api/restaurants/route.ts` ligne 21

### Code Erroné
```typescript
const restaurant = await db.select()
  .from(restaurants)
  .where(restaurants.id.eq(id))
  .limit(1)
  .get();  // ❌ ERREUR : .get() n'existe pas !
```

### Impact
- ❌ Erreur runtime : `TypeError: db.select(...).get is not a function`
- ❌ API non fonctionnelle
- ❌ Application crash au premier appel

### ✅ Correction Appliquée (lignes 268-273 du prompt)

```python
- ⚠️ SYNTAXE DRIZZLE ORM CORRECTE :
  • INTERDIT : `.where(...).limit(1).get()` (méthode .get() n'existe pas dans Drizzle)
  • CORRECT : `const rows = await db.select().from(table).where(eq(table.id, id)).limit(1); const item = rows[0];`
  • Ou utiliser : `const [item] = await db.select().from(table).where(eq(table.id, id)).limit(1);`
  • Pour les opérations WHERE, utiliser : `eq()`, `ne()`, `gt()`, `lt()`, etc. (importer depuis drizzle-orm)
  • FOREIGN KEYS dans schema : `integer('fk_id').references(() => otherTable.id)` (pas serial())
```

**Code Correct** :
```typescript
// Option 1
const rows = await db.select()
  .from(restaurants)
  .where(eq(restaurants.id, id))
  .limit(1);
const restaurant = rows[0];

// Option 2 (préférée)
const [restaurant] = await db.select()
  .from(restaurants)
  .where(eq(restaurants.id, id))
  .limit(1);
```

---

## 🔴 PROBLÈME #3 : Package.json Malformé (CRITIQUE)

### Symptôme
Clé vide dans l'objet `dependencies`.

### Fichier
`package.json` ligne 3

### Code Erroné
```json
{
  "dependencies": {
    "": "types/node@^20.4.2",  // ❌ Clé vide invalide
    "drizzle-orm": "0.29.4",
    ...
  }
}
```

### Impact
- ⚠️ npm install affiche des warnings
- ⚠️ Dépendance non installée correctement
- ⚠️ Potentiels problèmes de build

### ✅ Correction Appliquée (ligne 294 du prompt)

```python
- ⚠️ INTERDIT : Clés vides dans dependencies (ex: "": "types/node@..."). Toujours nommer correctement les packages.
```

**Ligne 347** :
```python
"10) VALIDER package.json : pas de clés vides, toutes les dépendances correctement nommées.\n\n"
```

**Code Correct** :
```json
{
  "dependencies": {
    "drizzle-orm": "0.29.4",
    "next": "^15.0.0",
    ...
  },
  "devDependencies": {
    "@types/node": "^20.4.2",  // ✅ Dans devDependencies
    ...
  }
}
```

---

## 🔴 PROBLÈME #4 : Page Racine Manquante (HAUTE)

### Symptôme
Aucun fichier `app/page.tsx` → erreur 404 sur la route `/`.

### Structure Actuelle
```
app/
  ├── home/page.tsx          ✅ Existe
  ├── restaurants/page.tsx   ✅ Existe
  ├── restaurant/[id]/page.tsx ✅ Existe
  └── page.tsx               ❌ MANQUANT
```

### Impact
- ❌ `GET / 404` au démarrage
- ❌ Utilisateur doit naviguer manuellement vers `/home`
- ❌ Mauvaise UX

### ✅ Correction Appliquée (lignes 332-334 du prompt)

```python
"1) SI C'EST LE PREMIER SEGMENT (vérifier Project Context) : Créer app/page.tsx (route racine '/') qui redirige vers la première page du flow (ex: '/home' ou '/restaurants').\n"
"   • Utiliser 'use client' + useRouter + useEffect pour la redirection côté client.\n"
"   • Exemple : export default function RootPage() { const router = useRouter(); useEffect(() => router.push('/home'), []); return null; }\n"
```

**Code Attendu** :
```typescript
'use client';

import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

export default function RootPage() {
  const router = useRouter();
  
  useEffect(() => {
    router.push('/home');
  }, [router]);
  
  return null;
}
```

---

## 🔴 PROBLÈME #5 : Dossier `components/` Manquant (MOYENNE)

### Symptôme
Le dossier `features/{domaine}/components/` n'est pas créé.

### Structure Actuelle
```
src/features/menu/
  ├── hooks/      ✅
  ├── mappers/    ✅
  ├── models/     ✅
  ├── services/   ✅
  └── components/ ❌ MANQUANT
```

### Impact
- ⚠️ Architecture incomplète
- ⚠️ Imports futurs cassés si on ajoute des composants
- ⚠️ Incohérence avec le prompt (ligne 221)

### ✅ Correction Appliquée (lignes 230, 235, 346 du prompt)

```python
• features/{domaine}/components/  (OBLIGATOIRE : UI spécifique au domaine, même si vide initialement)
• ⚠️ Créer TOUS les dossiers, même si certains sont vides (éviter les imports cassés).
"9) CRÉER le dossier features/{domaine}/components/ même s'il est vide (éviter les imports cassés futurs).\n"
```

---

## 🔴 PROBLÈME #6 : Foreign Key Incorrecte dans Schema (HAUTE)

### Symptôme
Utilisation de `serial()` pour une foreign key au lieu de `integer()`.

### Fichier
`src/db/schema.ts` ligne 13

### Code Erroné
```typescript
export const dishes = pgTable('dishes', {
  id: serial('id').primaryKey(),
  restaurantId: serial('restaurant_id').notNull(),  // ❌ ERREUR : serial() pour une FK !
  name: varchar('name', { length: 255 }).notNull(),
  ...
});
```

### Impact
- ❌ `serial()` crée une séquence auto-incrémentée (pour PRIMARY KEY)
- ❌ La FK ne référence pas correctement la table parent
- ❌ Pas de contrainte d'intégrité référentielle
- ❌ Erreurs potentielles lors des jointures

### ✅ Correction Appliquée (lignes 189, 273 du prompt)

```python
- FOREIGN KEYS : Utiliser `integer('column').references(() => table.id)`, JAMAIS `serial()` pour une FK.
• FOREIGN KEYS dans schema : `integer('fk_id').references(() => otherTable.id)` (pas serial())
```

**Code Correct** :
```typescript
export const dishes = pgTable('dishes', {
  id: serial('id').primaryKey(),
  restaurantId: integer('restaurant_id')
    .notNull()
    .references(() => restaurants.id),  // ✅ CORRECT
  name: varchar('name', { length: 255 }).notNull(),
  ...
});
```

---

## 📋 Récapitulatif des Corrections

| # | Problème | Fichier(s) Affecté(s) | Lignes Prompt | Priorité |
|---|----------|----------------------|---------------|----------|
| 1 | Migrations contradictoires | `drizzle/*.sql`, `schema.ts` | 188-195, 337-340 | 🔴 Critique |
| 2 | Syntaxe Drizzle `.get()` | `app/api/*/route.ts` | 268-273 | 🔴 Critique |
| 3 | Package.json malformé | `package.json` | 294, 347 | 🔴 Critique |
| 4 | Page racine manquante | `app/page.tsx` | 332-334 | 🔴 Haute |
| 5 | Dossier components/ absent | `src/features/*/components/` | 230, 235, 346 | 🟡 Moyenne |
| 6 | Foreign key incorrecte | `src/db/schema.ts` | 189, 273 | 🔴 Haute |

---

## 🎯 Résultat Attendu Après Régénération

### ✅ Migrations SQL Cohérentes
```sql
-- drizzle/0001_init.sql (Plan 1)
CREATE TABLE IF NOT EXISTS restaurants (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  ...
);

-- drizzle/0002_add_dishes.sql (Plan 3)
CREATE TABLE IF NOT EXISTS dishes (
  id SERIAL PRIMARY KEY,
  restaurant_id INTEGER NOT NULL REFERENCES restaurants(id),
  ...
);
-- Pas de redéfinition de 'restaurants' !
```

### ✅ API Routes Fonctionnelles
```typescript
// app/api/restaurants/route.ts
const [restaurant] = await db.select()
  .from(restaurants)
  .where(eq(restaurants.id, id))
  .limit(1);  // ✅ Pas de .get()
```

### ✅ Package.json Valide
```json
{
  "dependencies": {
    "drizzle-orm": "0.29.4",
    "next": "^15.0.0",
    ...
  },
  "devDependencies": {
    "@types/node": "^20.4.2",
    ...
  }
}
```

### ✅ Structure Complète
```
app/
  └── page.tsx  ✅ Route racine avec redirection

src/features/menu/
  ├── components/  ✅ Créé même si vide
  ├── hooks/
  ├── mappers/
  ├── models/
  └── services/
```

---

## 🚀 Prochaines Étapes

1. **Supprimer** le code généré actuel :
   ```bash
   rm -rf generated_code/
   ```

2. **Régénérer** avec le prompt corrigé :
   ```bash
   python -m app.main --spec data/spec.md
   ```

3. **Vérifier** :
   ```bash
   cd generated_code
   npm install
   npm run dev
   # ✅ Aucune erreur
   # ✅ GET / 200 (redirection vers /home)
   # ✅ Navigation fluide
   ```

4. **Tester** les migrations :
   ```bash
   npm run db:migrate
   # ✅ Migrations appliquées sans conflit
   ```

---

## 📝 Notes Importantes

### Mode Incrémental des Migrations
Le LLM doit maintenant :
1. ✅ Lire le `Project Context` pour voir les tables existantes
2. ✅ Créer de nouvelles migrations **sans redéfinir** les tables existantes
3. ✅ Utiliser `ALTER TABLE` pour modifier une table existante
4. ✅ Numéroter les migrations en séquence (0001, 0002, 0003...)

### Syntaxe Drizzle ORM
```typescript
// ❌ INTERDIT
.where(table.id.eq(value)).get()

// ✅ CORRECT
.where(eq(table.id, value))  // Importer eq() depuis drizzle-orm
const [item] = await query.limit(1);
```

### Foreign Keys
```typescript
// ❌ INTERDIT
restaurantId: serial('restaurant_id').notNull()

// ✅ CORRECT
restaurantId: integer('restaurant_id')
  .notNull()
  .references(() => restaurants.id)
```

---

**Date** : 22 octobre 2025  
**Statut** : ✅ Corrections complètes appliquées au prompt  
**Fichier modifié** : `app/prompts.py` (fonction `build_prompt_repo_plan_for_segment`)
