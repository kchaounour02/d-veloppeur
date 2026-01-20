# 🧾 Cahier des charges — Plateforme de Restauration « GustoWeb »

## 📍 Contexte

La plateforme **GustoWeb** permet aux utilisateurs de découvrir des restaurants, consulter leurs informations et visualiser les plats qu’ils proposent.  
Le parcours utilisateur se déroule comme suit :

1. **Page d’accueil** → Présentation de la plateforme avec logo et informations de contact.  
2. **Liste des restaurants** → Affichage de tous les restaurants disponibles.  
3. **Détails d’un restaurant** → Consultation du menu et des plats d’un restaurant sélectionné.

---

## 👥 User Stories

### US1 — Accéder à la page d’accueil
> En tant qu’utilisateur, je veux voir la page d’accueil avec le logo de GustoWeb et les informations de contact pour en savoir plus sur la plateforme.

### US2 — Accéder à la liste des restaurants
> En tant qu’utilisateur, je veux voir une liste complète des restaurants disponibles afin de pouvoir en sélectionner un.

### US3 — Consulter les plats d’un restaurant
> En tant qu’utilisateur, je veux pouvoir cliquer sur un restaurant et être redirigé vers sa page présentant ses plats.

---

## ⚙️ Spécifications Fonctionnelles

### 🧩 UC1 — Consulter la page d’accueil

**Objectif**  
Permettre à l’utilisateur d’accéder à la page d’accueil de GustoWeb contenant le logo, les informations de contact et un bouton permettant de découvrir la liste des restaurants.

**Préconditions**  
- L’utilisateur accède à l’application via son navigateur.  
- L’application est disponible et opérationnelle.

**Postconditions (succès)**  
- L’utilisateur visualise le logo, les informations de contact et le bouton « Découvrir les restaurants ».  
- Le bouton permet la redirection vers la liste des restaurants.

**Postconditions (échec)**  
- Si les informations ne peuvent pas être chargées, un message d’erreur ou un affichage par défaut apparaît, mais la navigation reste possible.

**Déroulé nominal**  
1. L’utilisateur accède à la page d’accueil.  
2. Le système affiche :  
   - Le logo de GustoWeb.  
   - Les informations de contact (email, téléphone, adresse, etc.).  
   - Un bouton « Découvrir les restaurants ».  
3. L’utilisateur clique sur le bouton.  
4. Le système redirige vers la page « Liste des restaurants » (UC2).

**Objets métiers**  
- **Plateforme** : `nom`, `baseline`, `version` (optionnel).  
- **Contact** : `email`, `telephone`, `adresse`, `horaires`.  
- **Élément visuel (Logo)** : `urlImage`, `texteAlternatif`.  
- **Bouton** : `libellé`, `destination`, `état`.

---

### 🧩 UC2 — Afficher la liste des restaurants

**Objectif**  
Afficher la liste complète des restaurants disponibles et permettre à l’utilisateur d’en sélectionner un.

**Préconditions**  
- L’utilisateur est sur la page « Liste des restaurants ».  
- Les données des restaurants sont disponibles dans le système.

**Postconditions (succès)**  
- La liste des restaurants est affichée.  
- Chaque restaurant est sélectionnable et mène à sa page de détails.

**Postconditions (échec)**  
- Si aucun restaurant n’est disponible, le système affiche un message « Aucun restaurant disponible pour le moment ».  
- Si un restaurant ne peut pas être affiché correctement, un visuel ou un texte de remplacement est utilisé.

**Déroulé nominal**  
1. L’utilisateur accède à la page de la liste des restaurants.  
2. Le système récupère les informations des restaurants.  
3. Les restaurants sont affichés sous forme de liste ou de cartes (nom, type de cuisine, localisation, image, note, etc.).  
4. L’utilisateur sélectionne un restaurant.  
5. Le système redirige vers la page de détails du restaurant sélectionné (UC3).

**Objets métiers**  
- **Restaurant** :  
  - `id`, `nom`, `typeCuisine`, `courteDescription`,  
  - `adresse`, `imageCouverture`, `note`, `heuresOuverture`.  
- **CatalogueRestaurants** : `restaurants[]`, `derniereMiseAJour`.

---

### 🧩 UC3 — Consulter les plats d’un restaurant

**Objectif**  
Permettre à l’utilisateur de consulter la fiche d’un restaurant et la liste des plats qu’il propose.

**Préconditions**  
- L’utilisateur a sélectionné un restaurant dans la liste.  
- Le restaurant existe dans le système et dispose de plats enregistrés.

**Postconditions (succès)**  
- Les informations du restaurant sont affichées.  
- La liste des plats disponibles est visible.  
- Un bouton ou lien permet de revenir à la liste des restaurants.

**Postconditions (échec)**  
- Si le restaurant n’existe pas : affichage d’un message « Restaurant introuvable ».  
- Si aucun plat n’est enregistré : message « Aucun plat disponible pour ce restaurant ».

**Déroulé nominal**  
1. L’utilisateur accède à la page de détails d’un restaurant.  
2. Le système identifie le restaurant sélectionné.  
3. Le système récupère les informations du restaurant (nom, type, adresse, etc.).  
4. Le système charge la liste des plats associés.  
5. Le système affiche :  
   - Les informations du restaurant.  
   - La liste des plats (nom, description, prix, catégorie).  
6. L’utilisateur peut cliquer sur un lien ou bouton « Retour » pour revenir à la liste des restaurants.

**Objets métiers**  
- **Restaurant** : `id`, `nom`, `typeCuisine`, `adresse`.  
- **Menu** : `restaurantId`, `plats[]`, `derniereMiseAJour`.  
- **Plat** :  
  - `id`, `nom`, `description`,  
  - `prix`, `categorie`, `disponible`.

