# Mediflow

Site de présentation de Mediflow : https://mediflow-eip.github.io

Prototype cliquable (données fictives) : https://mediflow-eip.github.io/prototype/

Projet EIP · Epitech · 2026–2027.

## Publier une actualité

1. Ajouter l'article en haut de `actualites/articles.json` (slug en minuscules avec des tirets, date au format `AAAA-MM-JJ`, tag, titre, résumé, paragraphes, et un bouton facultatif : `#contact`, `#trajet` ou `@prototype`).
2. Lancer `python outils/actus.py` (Pillow est nécessaire pour l'image d'aperçu LinkedIn : `pip install pillow`).
3. Commit et push : l'article est en ligne sur `https://mediflow-eip.github.io/actualites/<slug>/`, le lien à coller sur LinkedIn.

## Formulaires

Le formulaire de contact et l'inscription à la newsletter envoient un mail à mediflow.eip@gmail.com via FormSubmit (gratuit, sans compte). Au tout premier envoi, FormSubmit envoie un mail d'activation à cette adresse : il faut cliquer sur le lien pour activer les formulaires. Pour envoyer la newsletter, écrire un mail depuis cette boîte en mettant les abonné·es en copie cachée (Cci).
