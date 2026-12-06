# Exemple de dossier · Pilote Happy Hour à Pigalle

## Recommandation

Nous proposons un pilote à Pigalle en début de soirée en semaine. Sur la période commune du 2 au 29 novembre inclus, ce bar affiche 21 309 € de boissons pour 3 181 € de jeux, soit 6,70 € de boissons par euro de jeux. Batignolles atteint 5,87 et Bastille 5,02. La Planche apéro est le premier produit par chiffre d’affaires sur le fichier de ventes complet. Le ratio sert à choisir un point de départ pour le test.

## Schéma

Pour calculer ces valeurs, nous conservons deux grains. Une ligne de `fait_partie` est une partie. Une ligne de `fait_vente` est une ligne de vente. Les deux faits rejoignent `dim_date`. Le jeu retrouve son bar via `dim_borne` et la vente via `dim_bar`. Nos deux sommes utilisent les mêmes dates et une ligne de résultat par bar. Le fichier complet de ventes donne 7 031 lignes et 66 381 €. Nous comparons le nombre de ventes et les sommes avant de rapprocher les résultats.

## Pipeline

Le rejeu du lot étudiant en J4 n’ajoute aucune nouvelle partie au second passage. Nous contrôlons séparément le journal et l’état de la table des faits.

## Qualité

Le bilan du J3 rapproche 3 980 lignes lues, 3 884 chargées et 96 rejetées, soit 2,4 % de rejets.

## Limites et prochaine étape

Nous comparerons les euros de boissons par heure et le nombre de parties sur des créneaux équivalents avec et sans promotion. Nous noterons l’affluence et les événements qui pourraient modifier la comparaison et demanderons les coûts des produits avant d’interpréter la marge. Un historique court et l’absence de carte client au comptoir limitent les conclusions sur la saisonnalité et le comportement individuel. Le test devra établir l’effet de la promotion avant une extension.
