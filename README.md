# Mandats de syndic à reprendre

Prototype : copropriétés françaises dont le mandat de syndic arrive à échéance, et syndics qui les gèrent.

- Source : Registre national d'immatriculation des copropriétés (RNIC), data.gouv.fr, Licence Ouverte 2.0.
- Toute la France, un fichier par département. Le robot `.github/workflows/maj-quotidienne.yml` télécharge le RNIC chaque jour, découpe les données et publie le site sur Cloudflare Pages, accès réservé aux employés via Cloudflare Access.
- Les avis syndics sont un simple lien de recherche Google Maps : aucun avis n'est stocké.
