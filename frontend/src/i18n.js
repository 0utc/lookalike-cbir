// All user-facing strings live here (French by default, see SCOPE.md section 12).
const fr = {
  "app.name": "Lookalike",
  "nav.home": "Accueil",
  "nav.newSearch": "Nouvelle recherche",
  "nav.admin": "Admin",
  "footer.note": "Prix et stock simulés. Données : Amazon Berkeley Objects (Amazon.com), CC BY 4.0.",

  "home.textLabel": "Décrivez le produit (facultatif)",
  "home.textPlaceholder": "ex. chaise en bois",
  "home.drop": "Glissez une image ici",
  "home.choose": "Choisir un fichier",
  "home.camera": "Prendre une photo",
  "home.hint": "JPEG, PNG ou WebP, 5 Mo max",
  "home.preview": "Aperçu de l'image choisie",
  "home.replace": "Remplacer",
  "home.cancel": "Annuler",
  "home.search": "Rechercher",
  "home.searching": "Recherche en cours…",
  "home.suggestions": "Suggestions pour vous",
  "home.suggestionsError": "Impossible de charger les suggestions.",

  "results.title": "Résultats",
  "results.count": "{n} résultats",
  "results.count1": "1 résultat",
  "results.sorted": "Triés du plus au moins similaire",
  "results.queryText": "« {q} »",
  "results.queryImage": "image",
  "results.noRelevant": "Aucun produit ne ressemble assez à votre image.",
  "results.noRelevantHint": "Essayez une photo plus nette, sur fond uni, ou ajoutez un mot-clé.",
  "results.noMatch": "Aucun produit ne correspond à ces critères.",
  "results.seeSuggestions": "Voir les suggestions",
  "results.loading": "Chargement…",

  "filters.title": "Filtres",
  "filters.category": "Catégorie",
  "filters.all": "Toutes",
  "filters.price": "Prix (€)",
  "filters.min": "min",
  "filters.max": "max",
  "filters.brand": "Marque (nom exact)",
  "filters.inStock": "En stock",
  "filters.model": "Modèle",
  "filters.apply": "Appliquer",
  "filters.reset": "Réinitialiser",

  "score.label": "Similarité",
  "score.help": "Score cosinus de 0 à 1 : plus la barre est pleine, plus le produit ressemble à votre image. Un score élevé = très ressemblant ; en dessous du seuil, aucun résultat n'est affiché.",

  "product.back": "← Retour",
  "product.inStock": "En stock",
  "product.outOfStock": "Rupture de stock",
  "product.noDescription": "Pas de description disponible.",
  "product.findSimilar": "Trouver des produits similaires",
  "product.similar": "Produits similaires",
  "product.notFound": "Produit introuvable.",

  "errors.network": "Connexion impossible. Vérifiez votre réseau.",
  "errors.generic": "Une erreur est survenue. Réessayez.",
  "errors.retry": "Réessayer",
  "errors.invalidType": "Format non pris en charge. Choisissez une image JPEG, PNG ou WebP.",
  "errors.tooLarge": "Image trop lourde. La taille maximale est de 5 Mo.",
  "errors.unreadable": "Fichier illisible. Ce fichier n'est pas une image valide.",

  "admin.title": "Administration",
  "admin.token": "Jeton X-Admin-Token",
  "admin.products": "Produits",
  "admin.add": "+ Ajouter",
  "admin.edit": "Modifier",
  "admin.delete": "Supprimer",
  "admin.deleteConfirm": "Supprimer ce produit ?",
  "admin.confirm": "Confirmer",
  "admin.formAdd": "Ajouter un produit",
  "admin.formEdit": "Modifier le produit",
  "admin.name": "Nom",
  "admin.category": "Catégorie",
  "admin.brand": "Marque",
  "admin.price": "Prix",
  "admin.stock": "Stock",
  "admin.description": "Description",
  "admin.image": "Image (le vecteur est recalculé si elle change)",
  "admin.save": "Enregistrer",
  "admin.saved": "Enregistré.",
  "admin.deleted": "Produit supprimé.",
  "admin.needToken": "Saisissez le jeton administrateur pour modifier le catalogue.",
  "admin.unavailable": "Cette fonction d'administration n'est pas encore disponible côté API.",
  "admin.stockUnit": "en stock",
  "admin.prev": "Précédent",
  "admin.next": "Suivant",
};

export function t(key, vars = {}) {
  const s = fr[key] ?? key;
  return s.replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? ""));
}

export function formatPrice(price, currency = "EUR") {
  return new Intl.NumberFormat("fr-FR", { style: "currency", currency }).format(price);
}
