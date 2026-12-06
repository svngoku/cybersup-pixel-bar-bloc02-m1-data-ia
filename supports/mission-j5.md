# Mission J5 · Défendre la décision Happy Hour

Cybersup · M1 DATA/IA · Vendredi 11 décembre 2026

## Le message de Samia

> « On me propose de déplacer la borne de réserve vers le bar qui semble vendre le plus de boissons. Je soupçonne un total gonflé par la jointure. Votre mission aujourd’hui est de choisir où tester une Happy Hour arcade et de dire comment on saura si elle fonctionne. »

Garde la borne de réserve de J1 comme exemple de décision qui demanderait d’autres preuves, comme les files d’attente, le temps d’utilisation et la capacité du bar. Prépare la recommandation demandée par le projet Happy Hour.

## 9 h–11 h 15 · QCM, pannes puis préparation du projet

- **9 h–9 h 45.** QCM individuel de 45 minutes selon la consigne du cours. Aucun document, téléphone ni IA pendant le QCM.
- **9 h 50–10 h 45.** Salle des pannes. Depuis la racine du lab, lance `uv run --locked python lab.py panne 1` et adapte le numéro pour les autres cas. Pour chaque panne, note dans `rendus/j5_pannes.md` le symptôme, la requête de preuve, la cause, la correction sur la copie et le contrôle après correction.
- **10 h 45–11 h 15.** Dessine une ligne de partie et une ligne de vente. Prédis combien de lignes une jointure brute produit pour deux parties et trois ventes sur le même bar et explique l’effet sur chaque somme.

## 11 h 15–12 h · Prouver les deux grains

1. Ouvre `travail/j5_projet.py` et `donnees/ventes_bar.csv`. Dessine les chemins des deux faits vers le bar et la date. Pour `fait_partie`, suis le bar porté par `dim_borne`. Pour `fait_vente`, utilise `dim_bar`.
2. Amorce `dim_bar` et `fait_vente`. Vérifie que le montant d’une ligne de vente est la quantité multipliée par le prix unitaire.
3. Écris la requête ou la prédiction par laquelle tu reprends à 13 h. Elle doit te permettre de vérifier le nombre de ventes ou le chiffre d’affaires avant toute jointure entre résultats.

**12 h–13 h.** Pause déjeuner.

## 13 h–14 h · Prouver les agrégats et le ratio

1. Calcule séparément le CA boissons et le CA jeux pour chaque bar au même grain et sur la même période. Pour le ratio du kit, utilise le 2 au 29 novembre inclus pour les deux mesures.
2. Vérifie chaque total avant de rapprocher les deux agrégats. Calcule le ratio `CA boissons / CA jeux` en division décimale. Rends visible le cas d’un CA jeux nul avec un ratio indéfini.
3. Termine `rendus/j5_reponses.json`. Indique où tu lancerais le pilote et explique quel indicateur tu utiliserais pour en mesurer l’effet, sur quels créneaux et avec quelle comparaison.

**Preuve à montrer.** Deux agrégats vérifiés, le tableau des ratios avec la période et la recommandation fondée sur une mesure traçable. Prépare une explication de ce que ton ratio permet d’observer et de ce qu’il reste à mesurer pendant le pilote.

## 14 h–14 h 45 · Contre-vérifier et déposer

Demande à une autre équipe de relire une somme et les bornes de ta période. Termine `rendus/j5_dossier.md` selon la consigne du kit, avec au moins 1 200 caractères. Depuis la racine du lab, lance `uv run --locked python lab.py verifier j5`. Dépose `resultat-j5.txt` et `rendus/j5_dossier.md` avant **14 h 45**, et transmets aussi `rendus/j5_pannes.md` selon la consigne du cours.

### Test facultatif · Le premier du classement peut changer

Après avoir terminé le rendu officiel, calcule dans une feuille ou une base de test les ratios des deux périodes de cet extrait fictif. Une ligne `jeu` représente ici une partie valorisée en euros selon la convention du lab. Une ligne `boisson` représente un montant de vente.

```csv
jour,bar,type,montant_eur
2026-11-18,Test Nord,jeu,2
2026-11-18,Test Nord,jeu,3
2026-11-18,Test Nord,boisson,4
2026-11-18,Test Nord,boisson,5
2026-11-18,Test Nord,boisson,7
2026-11-18,Test Sud,jeu,10
2026-11-18,Test Sud,boisson,6
2026-11-19,Test Nord,jeu,20
2026-11-19,Test Nord,boisson,5
2026-11-19,Test Sud,jeu,5
2026-11-19,Test Sud,boisson,24
2026-11-19,Test Est,boisson,8
```

1. Compare le 18 novembre seul aux 18 et 19 novembre ensemble. Prédis puis vérifie le premier bar au ratio sur chaque période.
2. Garde Test Est visible dans le tableau sur deux jours. Écris le dénominateur et l’état de son ratio.
3. Pour Test Nord le 18, calcule ce qu’une jointure brute produirait avant de refaire les deux sommes séparées. Explique comment une erreur de jointure ou le choix de période pourrait changer la décision de Samia.

## À 15 h · Soutenance

Vous avez 7 minutes de présentation et 3 minutes de questions. Répartissez la parole. Montrez le chiffre principal et la requête qui le prouve, annoncez le périmètre, recommandez un site pilote puis décrivez le protocole de mesure. Le palmarès et la clôture commencent à 16 h 15.

## Si l’environnement bloque

Préviens le formateur. Trace sur papier les deux parties et les trois ventes de Test Nord le 18 novembre. Dessine les six correspondances de la jointure brute, puis reconstitue les deux sommes au bon grain. Utilise cette preuve pour reprendre la requête avec une équipe ou le poste de démonstration.
