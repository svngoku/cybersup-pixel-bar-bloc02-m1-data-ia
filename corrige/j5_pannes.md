# J5 · Exemple de rapport individuel de la salle des pannes

J’ai préparé les quatre bases de panne à partir de l’entrepôt de référence qui contient les faits de J4. La base saine contient **3 962 parties et 11 689 crédits**. J’ai reproduit les diagnostics et les réparations dans les fichiers `rendus/pannes/panne-N.db`.

Depuis la racine du labo, `uv run --locked python lab.py panne 1` crée la première copie. Adapte le numéro pour les autres cas. Pour les blocs SQL ci-dessous, ouvre la copie concernée dans un éditeur SQLite ou avec `sqlite3 -bail rendus/pannes/panne-1.db`. Le chemin utilisé par `ATTACH` est relatif à la racine du labo et ouvre la base de référence en lecture seule.

## Panne 1 · Chiffre d’affaires gonflé les 21 et 22 novembre

**Symptôme.** Le graphique montre un CA jeux anormalement haut ce week-end. La copie contient **4 358 parties et 12 874 crédits** sur l’ensemble de la période.

**Diagnostic.** Je regroupe les événements par la clé utilisée par le chargement du J4. Je compte séparément les groupes en double et les occurrences excédentaires.

```sql
WITH groupes AS (
    SELECT COUNT(*) AS n
    FROM fait_partie
    WHERE date_id IN (20261121, 20261122)
    GROUP BY date_id, heure, borne_key, score
    HAVING COUNT(*) > 1
)
SELECT COUNT(*) AS groupes_en_double,
       COALESCE(SUM(n - 1), 0) AS lignes_en_trop
FROM groupes;
```

Le résultat est **396 groupes et 396 lignes en trop**. La panne du labo a recopié les faits de ces deux dates. Les copies font passer le CA jeux de ces deux jours de **1 185 à 2 370 crédits**.

**Réparation.** Sur `panne-1.db`, je conserve la première occurrence de chaque clé sur ces deux journées.

```sql
BEGIN;
DELETE FROM fait_partie
WHERE date_id IN (20261121, 20261122)
  AND rowid NOT IN (
      SELECT MIN(rowid)
      FROM fait_partie
      WHERE date_id IN (20261121, 20261122)
      GROUP BY date_id, heure, borne_key, score
  );
COMMIT;
```

**Contrôle.** La même requête affiche **0 groupe et 0 ligne en trop**. Le total de la table revient à **3 962 parties et 11 689 crédits**.

## Panne 2 · Le total des CA par bar est trop faible

**Symptôme.** Le total direct vaut **11 689 crédits**, tandis que la somme des résultats après jointure avec `dim_borne` vaut **11 071 crédits**.

**Diagnostic.** J’utilise une jointure gauche pour rendre visibles les faits dont la borne manque.

```sql
SELECT f.borne_key, COUNT(*) AS parties, SUM(f.credits) AS credits
FROM fait_partie f
LEFT JOIN dim_borne b ON b.borne_key = f.borne_key
WHERE b.borne_key IS NULL
GROUP BY f.borne_key;
```

La clé **3** porte **194 parties et 618 crédits**. Dans la base saine, cette clé désigne **BAS-03**, à Bastille. La jointure interne du rapport écarte ces faits lorsque sa ligne de dimension est absente.

**Réparation.** Sur `panne-2.db`, je restaure la borne avec sa clé d’origine.

```sql
ATTACH DATABASE 'file:rendus/entrepot.db?mode=ro' AS saine;
BEGIN;
INSERT INTO dim_borne (borne_key, borne_id, bar, jeu, genre, editeur)
SELECT borne_key, borne_id, bar, jeu, genre, editeur
FROM saine.dim_borne
WHERE borne_key = 3 AND borne_id = 'BAS-03';
COMMIT;
DETACH DATABASE saine;
```

**Contrôle.** Le diagnostic renvoie **zéro ligne**. La somme du CA par bar rejoint **11 689 crédits** et la jointure retrouve les **3 962 parties**.

## Panne 3 · Les parties anonymes disparaissent du rapport par niveau

**Symptôme.** Le rapport après jointure avec les joueurs ne compte que **1 690 parties**. La table de faits contient toujours **3 962 parties**.

**Diagnostic.** Je recherche les clés de joueur qui apparaissent dans le fait et qui manquent dans la dimension.

```sql
SELECT f.joueur_key, COUNT(*) AS parties
FROM fait_partie f
LEFT JOIN dim_joueur j ON j.joueur_key = f.joueur_key
WHERE j.joueur_key IS NULL
GROUP BY f.joueur_key;
```

Le résultat est **2 272 parties** pour la clé **0**. Cette valeur rattache les parties sans carte au membre **ANONYME**. Sa disparition de la dimension les fait sortir du rapport construit en jointure interne.

**Réparation.** Sur `panne-3.db`, je restaure le membre d’origine.

```sql
ATTACH DATABASE 'file:rendus/entrepot.db?mode=ro' AS saine;
BEGIN;
INSERT INTO dim_joueur (joueur_key, carte, pseudo, ville, niveau)
SELECT joueur_key, carte, pseudo, ville, niveau
FROM saine.dim_joueur
WHERE joueur_key = 0;
COMMIT;
DETACH DATABASE saine;
```

**Contrôle.** Le diagnostic renvoie **zéro ligne**. La jointure retrouve **3 962 parties**, dont **2 272** pour le membre ANONYME.

## Panne 4 · Le dimanche 15 novembre a disparu du graphique

**Symptôme.** Le graphique passe du 14 au 16 novembre. Des parties ont pourtant été jouées le 15.

**Diagnostic.** Je cherche les jours référencés par les faits qui manquent dans le calendrier.

```sql
SELECT f.date_id, COUNT(*) AS parties, SUM(f.credits) AS credits
FROM fait_partie f
LEFT JOIN dim_date d ON d.date_id = f.date_id
WHERE d.date_id IS NULL
GROUP BY f.date_id;
```

Le jour **20261115** porte **157 parties et 449 crédits**. Le calendrier a perdu la ligne du dimanche 15 novembre. La jointure du graphique écarte ainsi cette journée.

**Réparation.** Sur `panne-4.db`, je restaure la date et tous ses attributs, dont le libellé du jour, le marqueur de week-end et le numéro de semaine.

```sql
ATTACH DATABASE 'file:rendus/entrepot.db?mode=ro' AS saine;
BEGIN;
INSERT INTO dim_date (date_id, date, jour_semaine, est_weekend, semaine, mois)
SELECT date_id, date, jour_semaine, est_weekend, semaine, mois
FROM saine.dim_date
WHERE date_id = 20261115;
COMMIT;
DETACH DATABASE saine;
```

**Contrôle.** Le diagnostic renvoie **zéro ligne**. Après jointure avec `dim_date`, le 15 novembre réapparaît avec **157 parties et 449 crédits**.

Si la copie contient les ventes du J5, la même date manquante rend aussi orphelines **323 lignes de vente et 3 049,50 €**. Dans la requête de diagnostic, remplace \`fait_partie\` par \`fait_vente\` et somme \`montant\`. La restauration du calendrier corrige les deux jointures.

## Contrôle final

Après chaque réparation, \`PRAGMA foreign_key_check;\` renvoie zéro ligne. Pour la panne 1, relance aussi le regroupement par clé métier, qui vérifie les doublons entre les faits.
