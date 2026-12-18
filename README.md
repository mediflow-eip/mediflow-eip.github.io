# Mediflow

Site de présentation de Mediflow : https://mediflow-eip.github.io

Prototype cliquable (données fictives) : https://mediflow-eip.github.io/prototype/

Projet EIP · Epitech · 2026–2027.

## Publier une actualité

Tout se fait sur GitHub, depuis le navigateur :

1. Ouvrir `actualites/articles.json` et cliquer sur le crayon (Edit).
2. Copier un article existant tout en haut de la liste et remplacer : `slug` (l'adresse, en minuscules avec des tirets), `date` (`AAAA-MM-JJ`), `tag`, `titre`, `resume`, `paragraphes`, et le bouton facultatif `lien` (`#contact`, `#trajet` ou `@prototype`). Pour un intertitre dans `paragraphes`, commencer la ligne par `## `, ou écrire une ligne courte numérotée comme `1. Prescription` (sans point final).
3. Cliquer sur « Commit changes ».

L'action « Actualités » (onglet Actions) génère alors la page, l'image d'aperçu LinkedIn et les cartes de la page d'accueil. Environ une minute après, l'article est en ligne sur `https://mediflow-eip.github.io/actualites/<slug>/`, le lien à coller sur LinkedIn. Si le fichier contient une erreur (virgule ou guillemet oublié), l'action échoue et indique la ligne.

En local, on peut aussi lancer `python outils/actus.py` (avec `pip install pillow`).

## Formulaires

Le formulaire de contact et l'inscription à la newsletter envoient un mail à mediflow.eip@gmail.com via FormSubmit (gratuit, sans compte). Au tout premier envoi, FormSubmit envoie un mail d'activation à cette adresse : il faut cliquer sur le lien pour activer les formulaires. Pour envoyer la newsletter, écrire un mail depuis cette boîte en mettant les abonné·es en copie cachée (Cci).
