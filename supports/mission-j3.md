# Mission J3 · Autoriser la publication du rapport

Cybersup · M1 DATA/IA · Mercredi 9 décembre 2026

## Le message de Samia

> « Le rapport des trois bars part demain. Un export s’ouvre et le traitement se termine, mais que se passe-t-il si une partie change de jour ou si une borne n’est plus reconnue ? J’ai besoin de savoir quelles lignes ont été acceptées et pourquoi les autres ont été rejetées. »

Au lancement, indique quelle erreur risquerait le plus de passer inaperçue entre un mauvais séparateur, un décalage d’heure et un identifiant mal écrit. Garde ton hypothèse pour la restitution.

## Avant la pause de 12 h à 13 h

De 11 h 30 à midi, complète le tableau des trois sources de l’atelier 3.1. Pour deux entrées brutes, écris la ligne attendue dans le format commun ou le motif du rejet. Montre où tu obtiens le jour civil à Paris. À 13 h, utilise l’une de ces lignes comme premier test.

## 13 h–13 h 50 · Prouver le contrat de lecture

1. Ouvre `travail/j3_etl.py`. Identifie les réglages propres à chaque export. Bastille est un CSV latin-1 à point-virgule avec date et heure séparées. Pigalle est un CSV UTF-8 à virgule. Batignolles est un JSON Lines avec un timestamp Unix en secondes.
2. Produis pour chaque source le même ensemble de champs métier, `horodatage`, `borne_id`, `carte`, `credits` et `score`. Garde la provenance pour diagnostiquer les rejets. Préserve les identifiants en tant que texte.
3. Vérifie une conversion Batignolles vers `Europe/Paris`. Compare le jour en UTC et le jour local avant de retirer l’information de fuseau pour respecter le format de sortie du lab.

**Preuve à montrer.** Une ligne brute et une ligne convertie pour chaque source, avec une explication du format et du jour retenu.

## 13 h 50–14 h 35 · Prouver les acceptations et les rejets

1. Normalise les identifiants avant les contrôles métier. Retrouve dans `rendus/borne.csv` la liste des bornes connues.
2. Choisis au moins un contrôle par catégorie à partir des règles du TP. Explique comment la première règle déclenchée détermine le motif d’une ligne qui viole plusieurs règles.
3. Vérifie qu’après normalisation deux variantes d’une même ligne reçoivent le traitement prévu sur la clé de dédoublonnage du kit.

**Preuve à montrer.** Une ligne acceptée après normalisation et une ligne rejetée avec son motif. Indique les champs de la clé utilisée pour repérer les doublons.

## 14 h 35–15 h 20 · Prouver le bilan du lot

1. Exécute `uv run --locked python travail/j3_etl.py` depuis la racine du lab. Ouvre `rendus/parties_nettoyees.csv`, `rendus/rejets.csv` et `rendus/j3_qualite.json`.
2. Vérifie que `lues = chargées + rejetées`, puis que la somme des rejets par motif retrouve le total des rejets. Calcule le taux de rejet avec le nombre de lignes lues comme dénominateur.
3. Prépare une phrase de décision. Indique ce qui te permettrait de publier le rapport demain et quelle anomalie tu souhaiterais faire confirmer par un bar.

**Preuve à montrer.** Les compteurs qui se rapprochent, un exemple de rejet traçable et la décision assortie de sa condition.

## 15 h 20–16 h 10 · Contre-expertise

Termine les trois preuves du TP, puis lis l’encadré expert du kit ou essaie l’extrait fictif ci-dessous dans un dossier de travail à part. La seule borne connue dans ce test est `DEMO-01`. Les crédits valides vont de 1 à 20, comme dans le lab.

```jsonl
{"ts":1795043700,"machine":" demo-01 ","card":"DEMO-C01","coins":2,"pts":120}
{"ts":1795043700,"machine":"DEMO-01","card":"DEMO-C01","coins":2,"pts":120}
{"ts":1795044300,"machine":"DEMO-01","card":null,"coins":0,"pts":135}
```

1. Avant d’exécuter ton test, prédis le jour local de la première partie, le nombre de lignes gardées et les motifs. Pour vérifier le fuseau, compare `datetime.fromtimestamp(ts, timezone.utc)` et `datetime.fromtimestamp(ts, ZoneInfo("Europe/Paris"))`.
2. Exécute tes contrôles. Affiche le jour local, l’identifiant normalisé et le sort de chaque ligne. Calcule le taux de rejet de ces trois lignes.
3. Imagine que le rapport regroupe les parties par jour UTC. Nomme les dates qui perdraient ou gagneraient la partie acceptée lorsque tu passes au jour de Paris.

## Revue et restitution

**16 h 10–16 h 30.** Échange une paire de lignes et un motif avec une autre équipe. Elle doit pouvoir expliquer ton résultat en relisant la règle et le format utilisé. Recalculez un compteur ensemble.

**16 h 30–17 h.** En 60 secondes, dis à Samia ce que tu as contrôlé, le nombre de lignes pris en compte et la limite résiduelle. Depuis la racine du lab, lance `uv run --locked python lab.py verifier j3`, puis dépose `resultat-j3.txt` sur EdSquare avant 17 h.

## Si l’environnement bloque

Préviens le formateur. En novembre 2026, 23 h 15 UTC le 18 correspond à 00 h 15 le 19 à Paris. Avec ce repère, remplis à la main trois lignes de résultat, souligne les champs qui deviennent identiques et calcule les compteurs. Reprends ensuite sur ton poste avec la prédiction écrite.
