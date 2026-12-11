# J5 · Rapport individuel de référence

Projet Happy Hour arcade · PIXEL BAR · Données du lab

## Ma recommandation à Samia

Je lancerais un pilote à **Pigalle, en début de soirée en semaine**. Du 2 au 29 novembre 2026 inclus, Pigalle enregistre **21 309 € de boissons pour 3 181 € de jeux**, soit **6,70 € de boissons par euro de jeux**. Batignolles réalise le CA boissons le plus élevé sur ces dates. Pigalle arrive en tête selon le critère choisi, le CA boissons rapporté au CA jeux. Ce ratio historique justifie le choix d’un site pilote. L’effet de la promotion reste à mesurer.

| Bar | CA jeux | CA boissons | Euros de boissons par euro de jeux |
| --- | ---: | ---: | ---: |
| Pigalle | 3 181 € | 21 309 € | 6,70 |
| Batignolles | 3 853 € | 22 626,50 € | 5,87 |
| Bastille | 4 391 € | 22 041 € | 5,02 |

## Schéma de l’entrepôt et calcul

| Table de faits | Grain et mesure | Chemin vers le bar |
| --- | --- | --- |
| `fait_partie` | Une ligne par partie. La somme des crédits donne le CA jeux avec la convention du lab, **1 crédit = 1 €**. | `borne_key` mène à `dim_borne`, dont l’attribut `bar` identifie le site. |
| `fait_vente` | Une ligne du fait représente une ligne de vente. Le montant vaut `quantite × prix_unitaire`. | `bar_key` mène à `dim_bar`, dont l’attribut `nom` identifie le site. |

Le calendrier `dim_date` est commun aux deux faits via `date_id`. J’applique le même filtre de dates des deux côtés et je groupe chaque fait par bar avant de réunir les résultats. Une jointure sur le détail associerait chaque vente à plusieurs parties du même bar et multiplierait les montants.

La requête suivante s’exécute sur `rendus/entrepot.db` après le chargement J5. Depuis `lab.py sql`, transmets le bloc SQL entier comme argument entre guillemets, ou ouvre la base avec un éditeur SQLite.

```sql
WITH jeux AS (
    SELECT b.bar, SUM(f.credits) AS ca_jeux
    FROM fait_partie AS f
    JOIN dim_borne AS b USING (borne_key)
    WHERE f.date_id BETWEEN 20261102 AND 20261129
    GROUP BY b.bar
), boissons AS (
    SELECT b.nom AS bar, SUM(v.montant) AS ca_boissons
    FROM fait_vente AS v
    JOIN dim_bar AS b USING (bar_key)
    WHERE v.date_id BETWEEN 20261102 AND 20261129
    GROUP BY b.nom
), comparaison AS (
    SELECT b.nom AS bar,
           COALESCE(j.ca_jeux, 0) AS ca_jeux,
           COALESCE(v.ca_boissons, 0) AS ca_boissons
    FROM dim_bar AS b
    LEFT JOIN jeux AS j ON j.bar = b.nom
    LEFT JOIN boissons AS v ON v.bar = b.nom
)
SELECT bar, ca_jeux, ca_boissons,
       ROUND(1.0 * ca_boissons / NULLIF(ca_jeux, 0), 2) AS ratio
FROM comparaison
ORDER BY 1.0 * ca_boissons / NULLIF(ca_jeux, 0) DESC, bar;
```

La liste des bars reste visible si l’un des agrégats est vide. Un CA jeux nul rend le ratio indéfini (`NULL`).

## Qualité et pipeline

- **ETL J3.** Les trois exports ont fourni **3 980 lignes**, dont **3 884 chargées** et **96 rejetées**, soit **2,4 %**. Les lignes rejetées sont conservées avec leur motif. Les 42 doublons constituent le premier motif de rejet.
- **ELT J4.** Le staging conserve les 80 lignes brutes du lot. Le premier passage ajoute 78 faits et le rejeu aucun. La cible reste à **3 962 parties** et **11 689 crédits**. Je rapproche le journal de l’état de la cible. Une comparaison des lignes par clé, avec leurs crédits, vérifie aussi la stabilité du contenu. L’historique compte 135 versions et chaque partie avec carte reprend le niveau valide à sa date.
- **Ventes J5.** Les **7 031 lignes** de `ventes_bar.csv` correspondent aux 7 031 lignes chargées. Le total de **66 381 €** couvre le fichier complet du 2 au 30 novembre. La **Planche apéro** est le premier produit par CA avec **27 648 €**. Pour le classement par ratio, j’ai utilisé la période commune du 2 au 29 novembre.

## Protocole du pilote et limites

Je comparerais chez Pigalle des créneaux **de semaine de 18 h à 20 h**, avec et sans offre, sur les mêmes jours et heures. Mon indicateur principal serait le **CA boissons par heure d’ouverture observée**, calculé sur chaque groupe de créneaux et comparé en euros par heure. Je suivrais aussi le nombre de parties et le CA jeux par heure. Si les coûts sont disponibles, je calculerais la marge avant de recommander l’extension. Je fixerais avec Samia le niveau de hausse attendu et les conditions sur le CA jeux avant le test.

Dans le lab, la tranche de 18 h à 20 h représente **20,6 %** du CA boissons global. Le ratio de Pigalle est de **5,22** les samedis du 7 au 28 novembre. Ces deux résultats motivent l’examen d’un créneau. Ils ne mesurent pas l’effet d’une promotion. Le fichier couvre environ un mois, les ventes ne sont pas reliées aux cartes joueurs et les coûts manquent. Je noterais les tournois, les variations d’affluence et les changements d’horaires pour interpréter les différences pendant le pilote.

## Fichiers à remettre

Le dossier s’enregistre dans `rendus/j5_dossier.md`. Après exécution du projet, `rendus/j5_reponses.json` doit contenir au minimum `ca_boissons_total`, `produit_star` et `bar_meilleur_ratio`. Depuis la racine du labo, `uv run --locked python lab.py verifier j5` génère `resultat-j5.txt`. La fiche de mission indique de déposer le dossier et le fichier de résultat avant **14 h 45**.

La salle des pannes a son propre rendu, `rendus/j5_pannes.md`. Pour chacun des quatre cas, indiquer le symptôme, la requête et la mesure avant correction, la cause, la correction appliquée sur la copie et le résultat du même contrôle après correction.
