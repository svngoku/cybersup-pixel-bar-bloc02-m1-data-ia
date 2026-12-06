# Mission J4 · Relancer un lot après une interruption

Cybersup · M1 DATA/IA · Jeudi 10 décembre 2026

## Le message de Samia

> « L’import a été interrompu. Je ne sais pas à quelle étape il s’est arrêté. Si on relance, comment prouver que les nouvelles parties seront chargées une fois et que les parties déjà présentes resteront intactes ? »

Suivez trois états pendant le TP. Le staging montre le lot brut reçu. Le journal décrit les passages arrivés à son écriture. La table de faits montre les parties effectivement comptées.

## Avant la pause de 12 h à 13 h

De 10 h 45 à midi, réalise les ateliers 4.1 et 4.2 à partir de `rendus/entrepot.db` produit en J2. Dans `travail/j4_pipeline.py`, repère les écritures vers `stg_parties`, `fait_partie` et `journal_chargement`. Observe les deux répétitions possibles, au sein du lot et entre le lot et l’entrepôt.

**Preuve de staging.** Fais le suivi d’une ligne du fichier à la table de staging. Vérifie que le nom de lot permet de compter les lignes reçues et de remplacer le seul lot rejoué.

## 13 h–14 h · Prouver le rejeu

1. Lance `uv run --locked python travail/j4_pipeline.py` deux fois depuis la racine du lab. Garde les nombres de lignes lues, insérées et présentes dans la cible après chaque passage. Pour l’atelier 4.3, explique comment tu retrouves ces nombres dans le journal et dans la cible.
2. Sur un schéma, délimite les écritures que tu veux valider ensemble et indique à quel moment une annulation laisse la cible inchangée. Un test de reprise vérifie cet effet observé. Un test de rejeu vérifie le résultat après une nouvelle exécution complète.
3. Commence l’atelier 4.4. Place sur une frise une partie jouée la veille d’un changement de niveau et une partie jouée à sa date d’effet.

**Preuve de rejeu.** Les deux entrées de journal, le nombre de faits stable entre les passages et la clé qui empêche de réinsérer une partie déjà connue. Après une interruption, vérifiez l’état de la cible et le journal séparément.

### Test facultatif · Le prochain fichier contient déjà une partie connue

Dans une base SQLite de test ou sur papier, utilise ces identifiants fictifs. L’identifiant `evenement` joue ici le rôle de clé de dédoublonnage. Pour le vrai lot, applique les colonnes définies par le kit.

```csv
lot,evenement,credits
A,DEMO-01,2
A,DEMO-02,3
A,DEMO-02,3
B,DEMO-02,3
B,DEMO-03,4
```

1. À partir d’une cible vide, prédis les lignes lues, ajoutées et présentes après chacun des passages `A`, `B`, `B`.
2. Dans la copie de test, simule une interruption pendant le premier passage de B. Insère les nouveaux faits dans une transaction ouverte, annule cette transaction avant sa validation, vérifie la cible et relance B.
3. Montre une trace avec les compteurs de chaque passage et l’état contrôlé après l’annulation. Le test doit démontrer qu’un événement ancien peut coexister dans le même lot qu’un événement inédit sans empêcher le chargement de ce dernier.

Ce test se fait après la preuve du TP ou après l’atelier de l’école si ton équipe a de l’avance. Garde la base de travail et les fichiers à rendre dans le lab.

## 14 h–15 h · Atelier Relations entreprises de l’école

## 15 h–15 h 40 · Prouver le niveau historique

Termine les ateliers 4.4 et 4.5. Fais correspondre une partie à la version valide avec `date_debut <= date < date_fin`. La partie à la date d’effet doit correspondre à la nouvelle version. Dans `rendus/j4_reponses.json`, vérifie séparément le CA du jour calendaire demandé et le CA historique au niveau or. Rédige `rendus/j4_etl_ou_elt.md` selon la consigne du kit, avec au moins 400 caractères.

**Preuve de version.** Une date d’effet et deux parties, chacune associée à un seul intervalle. Si tu choisis l’expert 4.6, vérifie aussi la résolution de `joueur_version_key`, y compris la clé `0` pour les parties anonymes.

## 15 h 40–15 h 55 · Relecture et dépôt

Montre ta preuve de rejeu à un autre groupe et fais relire le test de la date d’effet. Lance `uv run --locked python lab.py verifier j4` depuis la racine du lab. Dépose `resultat-j4.txt` sur EdSquare avant 15 h 55 et garde `rendus/entrepot.db` pour J5. L’intervention de la Gendarmerie nationale commence à 16 h.

## Si l’environnement bloque

Préviens le formateur. Dessine le staging et la cible du test fictif, puis remplis les compteurs à la main. Simule l’annulation en effaçant seulement les écritures de la transaction ouverte. Termine par une frise de deux versions et compare tes prédictions avec celles d’une équipe qui a démarré.
