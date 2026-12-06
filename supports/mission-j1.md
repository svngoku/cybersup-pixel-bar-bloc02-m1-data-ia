# Mission J1 · Auditer l’inventaire PIXEL BAR

Cybersup · M1 DATA/IA · Lundi 7 décembre 2026

## Le message de Samia

> « À 17 h, j’ai besoin de savoir quelles bornes et quels jeux figurent réellement dans notre inventaire. Nous exploitons trois bars. Le fichier du gérant fait pourtant apparaître quatre couples nom–adresse. Pouvez-vous m’expliquer cet écart et me dire où placer la borne de réserve ? »

Pour cette simulation, le critère annoncé est d’équilibrer le nombre de bornes entre les bars. Ta recommandation reste provisoire. Avant de déplacer la borne, indique quelle information supplémentaire tu demanderais, comme la fréquentation, l’espace disponible ou l’état des machines.

Ton équipe devra montrer trois preuves à Samia. Gardez une trace de vos décisions au fil du TP. Dans le groupe, une personne pilote le clavier, une autre vérifie les résultats et la troisième, si vous êtes trois, recueille les preuves. Échangez les rôles entre les phases.

## Avant la pause de 12 h à 13 h

Au lancement, vote pour une hypothèse expliquant le quatrième couple nom–adresse. Cherche ensuite dans `donnees/bornes_du_gerant.csv` deux enregistrements à comparer pour vérifier cette hypothèse. Garde une copie des lignes ou leurs identifiants pour en discuter.

De 11 h 30 à midi, dessine le modèle de l’atelier 1.1. Sur une ligne brute, surligne de trois couleurs les informations de la borne, du jeu et du bar. Relie les entités du modèle et explique à ton binôme de quel côté tu placeras la clé étrangère. À 13 h, repartez de ce schéma.

## 13 h–13 h 50 · Prouver l’identité

1. Dans `travail/j1_normaliser.py`, repère la fonction `canon` et les colonnes utilisées pour construire la table `bar`.
2. Prends deux variantes réelles que ton équipe estime être le même jeu et un titre que ta règle doit garder distinct. Prédis les résultats avant d’exécuter ton test.
3. Retrouve dans le CSV le nom associé à deux adresses différentes. Note les deux valeurs et propose comment conserver une seule ligne métier tout en gardant une trace de l’incertitude sur l’adresse.

**Preuve à montrer.** Un exemple avant/après et les lignes qui expliquent le couple en trop. À l’oral, distingue le nom qui identifie le bar dans ce fichier et l’adresse que tu veux confirmer.

## 13 h 50–14 h 35 · Prouver l’intégrité

1. Termine les tables `bar`, `jeu` et `borne`. Sur le schéma, précise ce que représente une ligne et où se trouvent les clés primaires et étrangères.
2. Contrôle le nombre de bornes avant et après chaque enrichissement. Vérifie que chaque borne garde son identifiant et que son bar et son jeu existent.
3. Contrôle que les dates d’installation sortent en `AAAA-MM-JJ` et que la base `rendus/pixel.db` contient les trois tables.

**Preuve à montrer.** Une borne suivie de la ligne brute jusqu’à ses deux références dans la base. Pour vérifier l’existence des références, pars d’un exemple où tu sais ce qui doit correspondre. Puis vérifie l’ensemble des lignes.

## 14 h 35–15 h 20 · Prouver le chiffre

1. Termine les trois réponses de l’atelier 1.4 dans `rendus/j1_reponses.json` à partir de SQLite.
2. Prépare une requête qui compte les bornes par bar. Relis le grain du résultat avant de proposer un bar pour recevoir la réserve. Prévois une règle explicite si plusieurs bars ont le même effectif.
3. Vérifie que le total des effectifs par bar rejoint le nombre de bornes présentes dans la base. Si les deux chiffres divergent, commence par examiner la jointure.

**Preuve à montrer.** La requête et son résultat, accompagnés d’une phrase de recommandation et d’une limite.

## 15 h 20–16 h 10 · Contre-expertise

Termine d’abord les trois preuves du TP. Si tu as terminé plus tôt, choisis l’atelier expert 1.5 du cahier de TP ou le test de robustesse ci-dessous. Tu peux reprendre l’activité choisie après la revue de ton binôme.

### Atelier expert 1.5

Suis l’énoncé du kit pour harmoniser les éditeurs et étendre ton modèle avec les joueurs et les parties. Montre une partie reliée à sa borne et explique comment le modèle représente une partie sans joueur connu. Cet atelier correspond au niveau expert du vérificateur.

### Test de robustesse facultatif

Samia vient de recevoir un nouvel extrait. Copie ces données fictives dans un fichier de travail séparé, par exemple `audit_j1_fictif.csv`, à côté du dossier du lab. Conserve tes données et tes rendus officiels dans leurs dossiers habituels.

```csv
borne,bar,adresse_bar,jeu
DEMO-01,Test Est,10 rue Exemple,Le Robot
DEMO-02,Test Ouest,20 rue Exemple,LE-ROBOT
DEMO-03,Test Est,99 rue Exemple,Le Robot
DEMO-02,Test Ouest,20 rue Exemple,Le Robot II
DEMO-04,Test Ouest,20 rue Exemple,Le Robot II
```

1. Prédis quelles variantes tu peux rapprocher automatiquement et quelles lignes doivent être revues. Préserve un titre de suite qui représente un jeu différent.
2. Écris deux contrôles. Le premier signale un bar portant plusieurs adresses. Le second signale un identifiant de borne qui apparaît avec deux jeux différents. Tu peux utiliser pandas ou une base SQLite de test.
3. Fais passer l’extrait dans tes contrôles. Note pour chaque alerte la clé, les valeurs en conflit et la question à poser à Samia. Propose un moyen de garder ces lignes à examiner avant leur chargement.

Ce défi est un entraînement. Il est réussi si ton test détecte les deux types de conflit, laisse le titre de suite distinct et produit une trace lisible. Tu peux montrer une sortie console ou une petite table de résultats.

## Revue et restitution

**16 h 10–16 h 30.** Échange une preuve avec une autre équipe. Le groupe qui relit doit se prononcer sur ces trois questions.

- Peux-tu retrouver les lignes brutes à partir de l’exemple montré ?
- La clé choisie identifie-t-elle bien une seule ligne de son entité ?
- La requête compte-t-elle des bornes au niveau du bar, avec un périmètre et une unité clairs ?

**À 16 h 30.** Prépare une réponse de 60 secondes pour Samia. Explique d’abord le quatrième couple, montre une preuve et propose un emplacement pour la réserve avec la limite de ton choix.

Lance `uv run --locked python lab.py verifier j1` depuis `pixel-bar-lab/`. Dépose le fichier officiel `resultat-j1.txt` sur EdSquare avant 17 h, selon la consigne du cours.

## Si l’installation bloque

Préviens le formateur et rejoins provisoirement le poste d’une équipe qui a démarré. Sur papier, compare deux lignes du CSV ou de l’extrait fictif, dessine les trois tables principales avec les clés, puis écris le résultat attendu d’un comptage par bar sur quelques lignes. Les mêmes trois preuves guident ensuite ta reprise sur le poste et la préparation du rendu officiel.
