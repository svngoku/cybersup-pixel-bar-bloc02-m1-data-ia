# PIXEL BAR · Ressources théoriques et techniques

Cybersup · M1 DATA/IA · Bloc 02

Du 7 au 11 décembre 2026

Les notions du matin préparent un geste que tu utiliseras dans le labo. Le cours se déroule de **9 h à 12 h**, puis de **13 h à 17 h**, avec la **pause déjeuner de 12 h à 13 h chaque jour**. Du lundi au mercredi, fais le mini-exemple et la question de vérification avant la pause, puis ouvre le TP à 13 h. Le jeudi, la mise en pratique guidée commence le matin. Le vendredi, le QCM et le diagnostic précèdent la préparation du projet.

Les mini-exemples utilisent des données fictives indépendantes du jeu de données PIXEL BAR. Prédis leur résultat, puis vérifie-le. Depuis le dossier des supports, lance `uv run --project "chemin/vers/pixel-bar-lab" --locked python demos-theorie.py j1`, en remplaçant le chemin et le jour. [Démonstrations exécutables](demos-theorie.py)

## Lexique des slides

### J1 · Inventaire et modèle relationnel

- **OLTP — Online Transaction Processing.** Enregistrer les opérations courantes, comme une partie ou une vente en caisse. **OLAP — Online Analytical Processing.** Analyser les données, par exemple comparer les crédits par jeu sur plusieurs semaines. [Oracle · OLTP et OLAP](https://www.oracle.com/database/what-is-oltp/)
- **Grain.** Ce que représente une ligne. Dans le CSV d’inventaire, c’est une borne inventoriée. Dans la table de faits de J2, c’est une partie jouée. [Kimball · Déclarer le grain](https://www.kimballgroup.com/2003/03/declaring-the-grain/)
- **Cardinalité.** Nombre minimal et maximal de liens pour un objet dans une association. Une borne appartient à un seul bar. Un bar peut accueillir de zéro à plusieurs bornes. [LaBRI · Cours Merise](https://www.labri.fr/perso/guibert/DocumentsEnseignement/merise2.pdf#page=42)
- **Clé primaire (PK) et clé étrangère (FK).** La PK identifie une ligne de façon unique. La FK référence une ligne dans la table cible, parfois la même table. Ainsi, `borne_id` identifie une borne et `borne.bar_id` retrouve son bar. [SQLite · Clés étrangères](https://www.sqlite.org/foreignkeys.html)
- **1FN, 2FN et 3FN.** La première forme normale demande une valeur par cellule. En 2FN, chaque attribut qui ne fait partie d’aucune clé candidate dépend de chaque clé candidate entière. Dans nos exemples de 3FN, un attribut descriptif se rattache à la clé sans passer par un autre attribut descriptif. L’adresse dépend du bar et se range dans `bar`. [IBM · Formes normales](https://www.ibm.com/think/topics/database-normalization)

### J2 · Entrepôt et analyse

- **Entrepôt de données.** Base d’analyse qui réunit des données préparées de plusieurs sources pour les comparer dans le temps. Le Hall des Scores dresse ce tableau à partir des exports des bars. [IBM · Entrepôt de données](https://www.ibm.com/think/topics/data-warehouse)
- **Schéma en étoile.** Une table centrale rassemble les lignes d’un événement ou d’un processus étudié. Des tables descriptives lui sont reliées par des clés. [Kimball Group · Schéma en étoile](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/star-schema-olap-cube/)
- **Fait, mesure et dimension.** Un fait représente ici une partie jouée. Une mesure en donne une valeur, par exemple les crédits dépensés. Une dimension apporte le contexte nécessaire pour filtrer ou regrouper, par exemple la date, la borne ou le joueur. [Kimball Group · Techniques de modélisation](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/)
- **Identifiant métier et clé de substitution.** `borne_id` est le code connu dans les fichiers du bar. L’entrepôt attribue `borne_key` à sa ligne de dimension. Ce lien rattache la partie à la description de la borne. [Kimball Group · Clés des dimensions](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/dimension-surrogate-key/)
- **Dimension conforme et constellation.** Une dimension conforme garde le même sens et les mêmes valeurs pour les attributs communs utilisés par plusieurs faits. Une constellation rassemble plusieurs tables de faits qui partagent des dimensions, comme les livraisons et les retours avec un calendrier commun. [Kimball Group · Dimensions conformes](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/conformed-dimension/)
- **Ratio.** Résultat d’une division. Pour « euros de boissons par euro de jeu », additionne chaque côté sur les mêmes bars et dates avant de diviser. Si le dénominateur est nul, le ratio est indéfini. [Kimball Group · Agréger avant de rapprocher](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/multipass-sql/)

### J3 · Import et qualité des données

- **ETL — Extract, Transform, Load.** Extraire les données, les transformer, puis les charger. Dans le labo, on prépare les lignes et leurs rejets à partir des exports. [IBM · ETL](https://www.ibm.com/think/topics/etl)
- **Format et encodage.** Le format décrit la structure du fichier, comme des colonnes en CSV ou un objet par ligne en JSON Lines. L’encodage indique comment lire les octets du texte pour retrouver les caractères, par exemple en UTF‑8 ou en Latin‑1. [pandas · CSV](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_csv.html) [pandas · JSON](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_json.html)
- **UTC — temps universel coordonné.** Référence commune pour dater un instant. Convertis l’instant dans le fuseau `Europe/Paris` avant d’en déduire le jour civil à Paris. [BIPM · UTC](https://www.bipm.org/en/time-department/utc) [Python · Fuseaux horaires](https://docs.python.org/3/library/zoneinfo.html)

### J4 · Chargement, rejeu et historique

- **ELT — Extract, Load, Transform.** Extraire les données, les charger dans le système cible, puis y exécuter les transformations. Dans le labo, cette dernière étape utilise SQLite. [IBM · ELT](https://www.ibm.com/think/topics/elt)
- **Staging.** Zone de préparation où l’on dépose le lot brut pour pouvoir le contrôler et le transformer avant son intégration aux tables du modèle. [IBM · Staging dans un pipeline](https://www.ibm.com/think/topics/etl)
- **Rejeu et idempotence.** Rejouer, c’est exécuter de nouveau le traitement sur un lot. S’il est idempotent, un passage supplémentaire du même lot laisse la cible métier dans le même état. Dans le kit, le journal enregistre les passages arrivés à son écriture. [Apache Airflow · Rejouer un traitement](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html#creating-a-task)
- **Transaction.** Ensemble d’écritures traitées comme une unité. `COMMIT` valide les écritures. `ROLLBACK` annule les écritures encore en cours dans la transaction. [SQLite · Transactions](https://www.sqlite.org/lang_transaction.html)
- **SCD2 — Slowly Changing Dimension de type 2.** On ajoute une ligne lors d’un changement pour conserver les versions. Un événement rejoint la version valide à sa date, avec une date de début incluse et une date de fin exclue. [Kimball Group · Type 2](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/)

### J5 · Comparer et décider

- **KPI — Key Performance Indicator.** Indicateur clé de performance. Choisis une mesure reliée à ton objectif, puis fixe la période et la cible qui permettent d’évaluer le pilote. [Microsoft Learn · Indicateurs et objectifs](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-kpi)
- **CA et marge.** Le chiffre d’affaires correspond au montant hors taxes des ventes sur une période. La marge commerciale sur les boissons déduit le coût d’achat des boissons vendues. Le kit permet de chiffrer le CA et le ratio étudié. Calculer la marge demande aussi les coûts d’achat. [Insee · Chiffre d’affaires](https://www.insee.fr/fr/metadonnees/definition/c1703) [Insee · Marge commerciale](https://www.insee.fr/fr/metadonnees/definition/c1774)

## J1 · Du fichier plat au modèle relationnel

### Avant le TP

- **Décrire la relation.** Une borne est installée dans un site à un instant donné. Un site peut accueillir plusieurs bornes. La clé primaire identifie une ligne. La clé étrangère indique la ligne correspondante dans une autre table.
- **Expliquer une dépendance.** Dans un inventaire à une ligne par borne, `borne_id` détermine `site_id`. C’est `site_id` qui détermine l’adresse. Conserver l’adresse dans la table des sites permet de la modifier une fois.
- **Distinguer les formes normales.** En 1NF, garde une valeur par cellule. En 2NF, avec une clé composée, chaque attribut qui ne fait pas partie d’une clé candidate dépend de la clé entière. En 3NF, repère les attributs métier qui dépendent d’un autre attribut non-clé, comme l’adresse qui dépend du site dans la ligne de borne.

### Mini-exemple · Un site change d’adresse

Deux bornes fictives `A07` et `A08` sont installées au site `NORD`. Dans le fichier plat, l’adresse est écrite deux fois. Avec deux tables, l’adresse ne figure que dans `site`.

```sql
PRAGMA foreign_keys = ON;
CREATE TABLE site (
  site_id TEXT PRIMARY KEY NOT NULL,
  adresse TEXT NOT NULL
);
CREATE TABLE borne (
  borne_id TEXT PRIMARY KEY NOT NULL,
  site_id TEXT NOT NULL REFERENCES site(site_id)
);
INSERT INTO site VALUES ('NORD', '8 rue des Lilas');
INSERT INTO borne VALUES ('A07', 'NORD'), ('A08', 'NORD');
UPDATE site SET adresse = '12 rue des Lilas' WHERE site_id = 'NORD';
```

Le résultat est une seule adresse à maintenir pour les deux bornes. Une insertion avec un `site_id` absent échoue si les clés étrangères sont activées sur cette connexion SQLite.

**Question avant la pause.** Une table a pour clé `(borne_id, jour)` et contient `nombre_de_parties` et `modele_de_borne`. Quel attribut faut-il déplacer si le modèle d’une borne est fixe ?

**Vérification.** Le modèle dépend de la borne seule. Le nombre de parties concerne la paire borne et jour. Dans le TP, demande-toi de la même façon où ranger l’adresse d’un bar et le titre canonique d’un jeu.

### Références à ouvrir

- Regarde les exemples de 1NF, 2NF et 3NF dans « What are the normal forms of database normalization? » pour expliquer les anomalies de mise à jour. [IBM · Database normalization](https://www.ibm.com/think/topics/database-normalization)
- Lis « Introduction » puis « Enabling Foreign Key Support » avant de montrer une insertion orpheline. Active `PRAGMA foreign_keys` avant d’ouvrir une transaction et vérifie-le sur la même connexion. [SQLite · Foreign Key Support](https://sqlite.org/foreignkeys.html)

## J2 · Déclarer le grain et contrôler une jointure

### Avant le TP

- **Partir du processus.** Quel événement mesure-t-on ? Que signifie une ligne ? Définis le grain avant de choisir les axes de lecture et les mesures.
- **Interroger l’étoile.** La table de faits porte les événements et les mesures. Les dimensions répondent à « quand ? », « où ? » et « qui ? ». Une clé de substitution est l’identifiant interne utilisé pour les relier.
- **Contrôler la jointure.** Une jointure à gauche conserve les faits. Le total des lignes peut quand même augmenter si la clé est dupliquée dans la dimension. Vérifie le côté « une » et identifie les correspondances manquantes.

### Mini-exemple · Trois passages, dont un sans salle reconnue

Trois passages valent 2, 4 et 3 crédits. Les deux premiers ont pour salle `NORD`. Le troisième porte le code `X`, absent de la dimension des salles.

```python
import pandas as pd

passages = pd.DataFrame({"salle_id": ["NORD", "NORD", "X"], "credits": [2, 4, 3]})
salles = pd.DataFrame({"salle_id": ["NORD"], "salle": ["Salle nord"]})
resultat = passages.merge(
    salles, on="salle_id", how="left", validate="many_to_one", indicator=True
)
print(len(resultat), resultat["credits"].sum())
print(resultat.loc[resultat["_merge"] == "left_only", "salle_id"].tolist())
```

Le résultat conserve **3 passages et 9 crédits**, avec `X` signalé à part. Une jointure interne ne garderait ici que 2 passages et 6 crédits. Un membre « inconnu » dans une dimension peut représenter une valeur absente lorsque le modèle le prévoit. Un code inattendu doit également rester visible dans les contrôles de qualité.

**Question avant la pause.** La salle `NORD` apparaît deux fois dans la dimension. Que se passe-t-il sans `validate` ?

**Vérification.** Chaque passage de `NORD` est recopié deux fois. On obtient 5 lignes et 15 crédits au lieu de 3 et 9. `validate="many_to_one"` signale la clé répétée avant de fabriquer cet agrégat.

### Références à ouvrir

- Présente les quatre décisions dans l’ordre qui va du processus métier aux faits mesurés. [Kimball Group · Four-Step Dimensional Design Process](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/four-4-step-design-process/)
- Lis « Keep Facts True to the Grain » pour expliquer pourquoi une mesure mensuelle cumulée placée dans chaque événement peut être comptée plusieurs fois. [Ralph Kimball · Declaring the Grain](https://www.kimballgroup.com/2003/03/declaring-the-grain/)
- Lis « 2.1. Determination of input data (FROM clause processing) » pour les jointures et « 2.4. Generation of the set of result rows » pour `GROUP BY`. [SQLite · SELECT](https://sqlite.org/lang_select.html)
- Lis les paramètres `how`, `indicator` et `validate`. L’exemple ci-dessus applique `many_to_one` pour contrôler l’unicité dans la table de droite. [pandas · DataFrame.merge](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.merge.html)

## J3 · Lire, normaliser et prouver la qualité

### Avant le TP

- **Lire le format réel.** Un CSV a un séparateur, un encodage et des colonnes. En JSON Lines, chaque ligne correspond à un objet JSON. Garde en texte les identifiants dont les zéros initiaux sont significatifs.
- **Donner un sens commun aux valeurs.** Normalise les codes, définis ce qui compte comme vide et convertis les heures dans le fuseau attendu avant de comparer des dates ou de chercher des doublons.
- **Rendre les rejets vérifiables.** Écris les règles avant de charger. Associe un motif à chaque ligne écartée. Vérifie que le nombre de lignes lues est égal au nombre chargé plus le nombre rejeté.

### Mini-exemple · Un changement de jour à Paris

Le timestamp Unix `1768519800` désigne le 15 janvier 2026 à 23 h 30 UTC. En heure de Paris, l’événement arrive le **16 janvier à 0 h 30**. Extraire seulement le jour UTC le rangerait dans le mauvais bilan local.

```python
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

instant = datetime.fromtimestamp(1768519800, tz=timezone.utc)
local = instant.astimezone(ZoneInfo("Europe/Paris"))
print(local.isoformat(timespec="minutes"))
# 2026-01-16T00:30+01:00
```

**Question avant la pause.** Sur 20 événements lus, 17 sont chargés, 2 sont des doublons et 1 a un format invalide. Quel est le taux de rejet et quelle trace gardes-tu ?

**Vérification.** Il y a 3 rejets sur 20, soit 15 %. Garde les trois lignes et leur motif, soit deux `doublon` et un `format_invalide` dans cet exemple. Dans ton bilan, précise si une ligne qui déclenche plusieurs règles reçoit un motif principal ou plusieurs annotations. Compare les comptes sur des lignes distinctes.

### Références à ouvrir

- Lis `sep`, `encoding`, `dtype` et `keep_default_na` dans les paramètres. Examine d’abord le fichier brut pour choisir ces valeurs. [pandas · read_csv](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_csv.html)
- Lis le paramètre `lines` pour comprendre la différence entre un document JSON unique et un fichier contenant un objet par ligne. [pandas · read_json](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_json.html)
- Lis « Using ZoneInfo » et « Data sources ». La première section montre les changements d’heure. La seconde explique quand le paquet `tzdata` est nécessaire. [Python · zoneinfo](https://docs.python.org/3/library/zoneinfo.html)
- Lis « Data quality dimensions » et prépare un contrôle mesurable pour la complétude, l’unicité ou la validité. Une colonne complète peut encore contenir des valeurs incorrectes. [Government Data Quality Framework · GOV.UK](https://www.gov.uk/government/publications/the-government-data-quality-framework/the-government-data-quality-framework#Data-quality-dimensions)

## J4 · Rejouer un lot et lire la bonne version

### Avant le TP

- **Distinguer transformation et chargement.** En ELT, le lot entre d’abord dans une zone intermédiaire, puis une partie de la transformation s’exécute dans le système cible. Un chargement incrémental traite un lot défini de nouvelles lignes ou de changements.
- **Prouver l’idempotence.** Rejouer la même entrée mène au même état cible. Suis séparément les lignes lues, les lignes insérées lors de chaque exécution et le contenu du résultat.
- **Conserver l’histoire.** En SCD type 2, une nouvelle version reçoit sa propre clé. Une jointure à la date utilise un début inclus et une fin exclue. Les changements liés à un même chargement peuvent être regroupés dans une transaction pour être validés ensemble.

### Mini-exemple · Un même lot deux fois

Un lot fictif contient les événements `E03` et `E04`. Dans une table vide où `event_id` est unique, le premier passage ajoute 2 lignes. Le second ajoute 0 ligne si le conflit sur l’identifiant représente un rejeu du même événement. Compare le contenu cible entre les deux passages et conserve les deux comptes d’insertion dans le journal.

```sql
CREATE TABLE evenement (
  event_id TEXT PRIMARY KEY NOT NULL,
  credits INTEGER NOT NULL
);
-- Exécuter le bloc qui suit deux fois.
BEGIN;
INSERT INTO evenement VALUES ('E03', 4), ('E04', 7)
ON CONFLICT(event_id) DO NOTHING;
SELECT changes() AS lignes_inserees;
COMMIT;
SELECT event_id, credits FROM evenement ORDER BY event_id;
```

Le contenu reste `E03 · 4`, `E04 · 7`. Si le même identifiant arrive avec une valeur modifiée, définis d’abord une règle métier pour distinguer doublon et correction. Dans PIXEL BAR, lis la clé métier et l’anti-jointure du TP.

**Question avant la pause.** Une ancienne version prend fin le 1er juin. La suivante commence le 1er juin. Quelle version doit décrire un événement daté du 1er juin ?

**Vérification.** La nouvelle. Avec `debut <= date AND date < fin`, la date ne correspond qu’à un intervalle. Si une fin ouverte vaut `NULL` dans ton modèle, traite-la explicitement avec `fin IS NULL OR date < fin`.

### Références à ouvrir

- Lis « 2. Transactions » et « 2.3. Implicit versus explicit transactions » pour différencier une validation automatique d’un ensemble d’écritures entouré par `BEGIN` et `COMMIT`. [SQLite · Transaction](https://www.sqlite.org/lang_transaction.html)
- Lis « 2. Description » pour comprendre le lien entre `ON CONFLICT` et la contrainte d’unicité. Repère la différence entre `DO NOTHING` et `DO UPDATE`. [SQLite · UPSERT](https://www.sqlite.org/lang_upsert.html)
- Lis « Creating a task » pour le conseil sur les relectures de la même partition et les résultats sûrs au rejeu. Le cours applique le principe avec SQLite. [Apache Airflow · Best Practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html#creating-a-task)
- Repère la nouvelle clé, les dates de validité et l’indicateur de version courante. Identifie la version à laquelle un fait doit se rattacher à sa date. [Kimball Group · Type 2: Add New Row](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/)

## J5 · Comparer deux faits et défendre une décision

### Avant de reprendre le projet à 13 h

- **Aligner les périmètres.** Écris le grain de chaque fait, la période, le regroupement et l’unité. Agrège séparément les faits au grain commun avant de rapprocher les résultats.
- **Auditer le ratio.** Garde visibles le numérateur et le dénominateur. Un dénominateur absent ou nul donne un ratio non calculable. Vérifie que les totaux tiennent encore avant et après le rapprochement.
- **Passer du constat à la décision.** Une comparaison historique sert à formuler une hypothèse. Pour tester une offre, fixe à l’avance un indicateur et une période. Compare des créneaux éligibles similaires avec et sans offre, par répartition aléatoire si possible.

### Mini-exemple · Deux passages et trois ventes

Pour un même site et un même jour, deux passages génèrent **7 €** au total, avec 2 € et 5 €. Trois ventes génèrent **14 €**, avec 3 €, 5 € et 6 €. Une jointure directe sur site et jour produit 6 paires. Chaque passage est compté trois fois et chaque vente deux fois. Les faux totaux sont 21 € et 28 €, alors que le rapport réel ventes sur passages vaut **14 ÷ 7 = 2**.

La méthode consiste à produire un total par site et par jour dans chaque table, puis à joindre ces deux résultats. En SQL, une clause `WITH` peut nommer les deux agrégats. Dans SQLite, `1.0 * ca_ventes / NULLIF(ca_passages, 0)` force une division décimale et renvoie `NULL` lorsque le dénominateur vaut zéro.

**Question avant la reprise.** Les ventes augmentent après l’introduction d’une offre, pendant un week-end exceptionnellement fréquenté. Quel constat peux-tu défendre ?

**Vérification.** L’augmentation est mesurée sur la période observée. La fréquentation et l’offre ont changé ensemble. Pour mieux isoler l’effet de l’offre, compare-la à des créneaux similaires avec la même définition de l’indicateur. Dans le dossier, précise ce que tes données permettent d’observer et ce qui reste à tester.

### Références à ouvrir

- Reproduis l’exemple pédagogique de multiplication des lignes, puis compare-le à la méthode qui interroge chaque fait séparément. [Kimball Group · Multipass SQL to Avoid Fact-to-Fact Table Joins](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/multipass-sql/)
- Repère comment des axes de regroupement cohérents permettent de rapprocher des résultats issus de deux faits. [Kimball Group · Conformed Dimensions](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/conformed-dimension/)
- Lis « 2. Ordinary Common Table Expressions » pour structurer et tester séparément chaque agrégat avant la jointure. [SQLite · The WITH Clause](https://www.sqlite.org/lang_with.html)
- Lis les premières lignes de la section A2.1 pour distinguer l’historique observé d’un test conçu avec un groupe de comparaison. [HM Treasury · Magenta Book, annexe A, p. 20](https://assets.publishing.service.gov.uk/media/6a049bf75f39105e0848a21e/CCS0126982978-004_PN10640792_Magenta_Book_Annex_A_WEB_ACCESSIBLE__4_.pdf#page=20)
