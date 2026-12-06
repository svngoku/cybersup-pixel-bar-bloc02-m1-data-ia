# Mission J2 · Défendre le classement des jeux

Cybersup · M1 DATA/IA · Mardi 8 décembre 2026

## Le message de Samia

> « Deux classements circulent. L’un compte les parties, l’autre additionne les crédits. Et si les deux désignaient un jeu différent ? Avant de transmettre les chiffres aux gérants, je veux savoir ce que mesure chaque classement et vérifier qu’aucune partie n’a disparu. »

Au lancement, vote pour une hypothèse. Dans ton équipe, changez de rôle entre les phases. Une personne construit, une autre vérifie et, si vous êtes trois, la troisième collecte les preuves.

## Avant la pause de 12 h à 13 h

Sur quelques parties, indique ce que représente une ligne et prédis ce qui se passe pour la partie sans carte si le joueur anonyme manque lors d’une jointure interne. De 11 h 30 à midi, complète la matrice en bus de l’atelier 2.1 pour les parties et les ventes. Écris le grain d’une ligne de `fait_partie` et le nombre de lignes attendu après la jointure témoin. Reprends cette prédiction à 13 h.

## 13 h–13 h 50 · Prouver le grain

1. Reprends les données normalisées de J1 et `donnees/parties_propres_novembre.csv` dans `travail/j2_etoile.py`.
2. Construis `dim_date`, `dim_borne` et `dim_joueur`. Distingue la clé métier `borne_id` de la clé `borne_key` attribuée dans l’entrepôt.
3. Vérifie que les clés utilisées pour rejoindre les dimensions sont uniques. Affecte la clé `0` à la ligne `ANONYME` et vérifie que celle-ci existe une seule fois.

**Preuve à montrer.** Un schéma de l’étoile annoté avec le grain du fait et les trois chemins de jointure. Entoure la clé qui permet de conserver une partie sans carte.

## 13 h 50–14 h 35 · Prouver la jointure

1. Enrichis les parties avec leurs clés de dimensions. Compte les lignes avant et après chaque jointure et compte les clés manquantes.
2. Prends une partie avec carte et une sans carte. Suis leur chemin du CSV jusqu’à `fait_partie` et explique l’origine de leurs clés.
3. En cas d’écart, cherche si des clés introuvables ont fait disparaître des faits ou si des clés dupliquées les ont multipliés.

**Preuve à montrer.** Les compteurs avant/après et une partie sans carte retrouvée dans l’étoile. Une seule égalité des totaux peut masquer deux erreurs qui se compensent. Vérifie aussi les correspondances.

## 14 h 35–15 h 20 · Prouver les deux classements

1. Termine les réponses de l’atelier 2.4 dans `rendus/j2_reponses.json`. Écris une requête qui affiche côte à côte le nombre de parties et la somme des crédits par jeu.
2. Classe les jeux une fois par volume, une fois par crédits, sur le même périmètre. Précise la période, l’unité et la règle choisie en cas d’égalité.
3. Rapproche le total des parties et le total des crédits après regroupement de leurs totaux dans `fait_partie`. Les deux mesures décrivent des choses différentes. Si tu présentes un CA en euros, annonce la convention du lab, qui valorise **1 crédit à 1 €**.

**Preuve à montrer.** Les premiers jeux des deux classements, une requête de contrôle et une phrase expliquant ce que suggère chaque mesure à Samia.

## 15 h 20–16 h 10 · Contre-expertise

Termine les trois preuves du TP, puis choisis l’expert 2.5 du cahier ou le test facultatif. Pour l’expert, suis l’énoncé et vérifie que ta vue du CA par bar et jour retrouve le total sur le même périmètre.

### Test facultatif · Quand les classements s’inversent

Copie ces données fictives dans une feuille ou une base SQLite de test. L’identifiant `0` représente le joueur anonyme.

```csv
jour,borne,joueur_key,credits
2026-11-18,DEMO-01,1,1
2026-11-18,DEMO-01,0,1
2026-11-19,DEMO-01,2,1
2026-11-18,DEMO-02,1,3
2026-11-19,DEMO-02,2,3
```

```csv
borne,jeu,bar
DEMO-01,Circuit,Test Nord
DEMO-02,Drift,Test Sud
DEMO-03,Puzzle,Test Est
```

1. Prédis les deux premiers jeux et vérifie tes calculs sur les deux jours. Puis filtre sur un seul jour et annonce le périmètre de ton résultat.
2. Affiche Test Est avec zéro partie en partant de la dimension. Vérifie que tu comptes une colonne du fait et explique pourquoi `COUNT(*)` peut donner `1` pour ce bar après un `LEFT JOIN`.
3. Montre comment le total change si tu écartes les parties anonymes. Garde trois traces lisibles, une ligne par preuve.

## Revue et restitution

**16 h 10–16 h 30.** Une autre équipe relit ta requête. Demande-lui de retrouver le grain de sortie, l’unité de chaque mesure et une vérification qui détecte un gonflement des faits.

**16 h 30–17 h.** En 60 secondes, donne à Samia le résultat des deux classements et la preuve que les jointures conservent les parties. Depuis la racine du lab, lance `uv run --locked python lab.py verifier j2`. Dépose `resultat-j2.txt` sur EdSquare avant 17 h et conserve `rendus/entrepot.db` pour J4.

## Si l’environnement bloque

Calcule les deux classements sur les cinq parties fictives. Dessine les jointures et annote la ligne anonyme et le bar sans partie. Préviens le formateur et utilise cette feuille pour reprendre sur le poste quand il est prêt.
