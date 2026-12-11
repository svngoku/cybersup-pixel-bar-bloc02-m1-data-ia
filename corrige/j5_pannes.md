# J5 · Exemple de rapport individuel de la salle des pannes

J’ai préparé les quatre bases de panne à partir de l’entrepôt de référence qui contient les faits de J4. La base saine contient **3 962 parties et 11 689 crédits**. J’ai reproduit les diagnostics et les réparations dans les fichiers `rendus/pannes/panne-N.db`.

## Préparer le labo

Ouvre un terminal à la racine du labo, là où se trouve `lab.py`, et contrôle l’entrepôt de référence.

```bash
uv run --locked python lab.py sql "SELECT COUNT(*) AS parties, SUM(credits) AS credits FROM fait_partie"
```

Le résultat attendu après J4 est **3 962 parties et 11 689 crédits**. Pour chaque panne, commence par la commande `lab.py panne`. Après le message « est prêt », ouvre le fichier indiqué avec `sqlite3` ou un éditeur SQLite. Dans la console `sqlite3`, la commande `.databases` permet de vérifier que `main` est bien le fichier `panne-N.db`. Colle ensuite les blocs SQL dans cette même session. À la fin du cas, tape `.quit` pour revenir au terminal.

Pour les réparations des dimensions, `ATTACH` donne accès à l’entrepôt sain sous le nom `saine`. Le chemin est relatif à la racine du labo et `mode=ro` ouvre la référence en lecture seule. `BEGIN` ouvre la transaction dans la copie et `COMMIT` valide la correction.

## Panne 1 · Chiffre d’affaires gonflé les 21 et 22 novembre

**Symptôme.** Le graphique montre un CA jeux anormalement haut ce week-end. La copie contient **4 358 parties et 12 874 crédits** sur l’ensemble de la période.

### 1. Créer et ouvrir la copie

```bash
uv run --locked python lab.py panne 1
sqlite3 -bail -header -column rendus/pannes/panne-1.db
```

### 2. Prouver la cause

Je regroupe les événements par date, heure, borne et score, la clé utilisée pour le rapprochement du J4. `HAVING COUNT(*) > 1` isole les groupes répétés. Pour chaque groupe de taille `n`, une seule occurrence doit rester, d’où `n - 1` lignes en trop.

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

### 3. Réparer la copie

Sur `panne-1.db`, je conserve la ligne avec le plus petit `rowid` pour chaque clé. Le filtre sur les deux dates limite la suppression au week-end concerné.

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

### 4. Vérifier la réparation

Je relance la requête de diagnostic. Elle affiche **0 groupe et 0 ligne en trop**. Je vérifie aussi le total de la table, qui revient à **3 962 parties et 11 689 crédits**.

```sql
SELECT COUNT(*) AS parties, SUM(credits) AS credits
FROM fait_partie;
```

## Panne 2 · Le total des CA par bar est trop faible

**Symptôme.** Le total direct vaut **11 689 crédits**, tandis que la somme des résultats après jointure avec `dim_borne` vaut **11 071 crédits**.

### 1. Créer et ouvrir la copie

```bash
uv run --locked python lab.py panne 2
sqlite3 -bail -header -column rendus/pannes/panne-2.db
```

### 2. Prouver la cause

La jointure gauche garde tous les faits. Lorsque la borne manque, sa clé côté dimension vaut `NULL`. Le regroupement indique quelle clé est touchée ainsi que le nombre de parties et le CA associés.

```sql
SELECT f.borne_key, COUNT(*) AS parties, SUM(f.credits) AS credits
FROM fait_partie f
LEFT JOIN dim_borne b ON b.borne_key = f.borne_key
WHERE b.borne_key IS NULL
GROUP BY f.borne_key;
```

La clé **3** porte **194 parties et 618 crédits**. Dans la base saine, cette clé désigne **BAS-03**, à Bastille. La jointure interne du rapport écarte ces faits lorsque sa ligne de dimension est absente.

### 3. Réparer la copie

Sur `panne-2.db`, je restaure la ligne complète de BAS-03. Les 194 faits portent déjà la clé `3`. En restaurant cette même clé, ils retrouvent leur borne et leur bar.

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

### 4. Vérifier la réparation

Je relance le diagnostic et j’obtiens **zéro ligne**. La jointure utilisée par les agrégats par bar retrouve les **3 962 parties et 11 689 crédits**.

```sql
SELECT COUNT(*) AS parties_rattachees, SUM(f.credits) AS credits
FROM fait_partie f
JOIN dim_borne b ON b.borne_key = f.borne_key;
```

## Panne 3 · Les parties anonymes disparaissent du rapport par niveau

**Symptôme.** Le rapport après jointure avec les joueurs ne compte que **1 690 parties**. La table de faits contient toujours **3 962 parties**.

### 1. Créer et ouvrir la copie

```bash
uv run --locked python lab.py panne 3
sqlite3 -bail -header -column rendus/pannes/panne-3.db
```

### 2. Prouver la cause

Je recherche les clés de joueur présentes dans le fait et manquantes dans la dimension. Le regroupement par clé permet de voir si l’écart vient du membre anonyme.

```sql
SELECT f.joueur_key, COUNT(*) AS parties
FROM fait_partie f
LEFT JOIN dim_joueur j ON j.joueur_key = f.joueur_key
WHERE j.joueur_key IS NULL
GROUP BY f.joueur_key;
```

Le résultat est **2 272 parties** pour la clé **0**. Cette valeur rattache les parties sans carte au membre **ANONYME**. Sa disparition de la dimension les fait sortir du rapport construit en jointure interne.

### 3. Réparer la copie

Sur `panne-3.db`, je restaure le membre ANONYME de clé `0`. La clé déjà stockée dans les faits permet de retrouver la ligne réinsérée.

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

### 4. Vérifier la réparation

Je relance le diagnostic et j’obtiens **zéro ligne**. La jointure retrouve **3 962 parties**, dont **2 272** pour le membre ANONYME.

```sql
SELECT COUNT(*) AS parties_rattachees,
       COUNT(CASE WHEN j.joueur_key = 0 THEN 1 END) AS parties_anonymes
FROM fait_partie f
JOIN dim_joueur j ON j.joueur_key = f.joueur_key;
```

## Panne 4 · Le dimanche 15 novembre a disparu du graphique

**Symptôme.** Le graphique passe du 14 au 16 novembre. Des parties ont pourtant été jouées le 15.

### 1. Créer et ouvrir la copie

```bash
uv run --locked python lab.py panne 4
sqlite3 -bail -header -column rendus/pannes/panne-4.db
```

### 2. Prouver la cause

Je cherche les jours référencés par les faits qui manquent dans le calendrier. Compter les parties et sommer leurs crédits confirme que le jour manquant a de l’activité.

```sql
SELECT f.date_id, COUNT(*) AS parties, SUM(f.credits) AS credits
FROM fait_partie f
LEFT JOIN dim_date d ON d.date_id = f.date_id
WHERE d.date_id IS NULL
GROUP BY f.date_id;
```

Le jour **20261115** porte **157 parties et 449 crédits**. Le calendrier a perdu la ligne du dimanche 15 novembre. La jointure du graphique écarte ainsi cette journée.

### 3. Réparer la copie

Sur `panne-4.db`, je restaure la date et tous ses attributs, dont le libellé du jour, le marqueur de week-end et le numéro de semaine. Les rapports par jour et par week-end peuvent de nouveau utiliser ces attributs.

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

### 4. Vérifier la réparation

Je relance le diagnostic et j’obtiens **zéro ligne**. Après jointure avec `dim_date`, le dimanche 15 novembre réapparaît avec **157 parties et 449 crédits**.

```sql
SELECT d.date, d.jour_semaine,
       COUNT(*) AS parties, SUM(f.credits) AS credits
FROM fait_partie f
JOIN dim_date d ON d.date_id = f.date_id
WHERE d.date_id = 20261115
GROUP BY d.date, d.jour_semaine;
```

**Avec les ventes déjà chargées en J5.** Le calendrier est partagé par les deux faits. Le contrôle ci-dessous donne **323 lignes de vente et 3 049,50 €** avant la restauration, puis **0 ligne et 0 €** après.

```sql
SELECT COUNT(*) AS ventes_orphelines,
       COALESCE(SUM(v.montant), 0) AS ca_orphelin
FROM fait_vente v
LEFT JOIN dim_date d ON d.date_id = v.date_id
WHERE d.date_id IS NULL;
```

## Contrôle final

Après chaque réparation, `PRAGMA foreign_key_check;` renvoie zéro ligne. Pour la panne 1, le regroupement par clé métier vérifie aussi les doublons entre les faits.

Dans le rendu individuel `rendus/j5_pannes.md`, consigne pour chaque cas le nom de la copie, le symptôme, la requête et son résultat avant correction, la cause, la réparation et le résultat du même contrôle après correction.
