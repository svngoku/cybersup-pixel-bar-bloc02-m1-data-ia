"""J1 : normaliser l’inventaire et le charger dans SQLite."""

from contextlib import closing
import json
import os
import re
import sqlite3
from tempfile import TemporaryDirectory
import pandas as pd

# Partir de l’emplacement du script pour retrouver les chemins du labo.
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")

# Lire le fichier brut comme du texte pour conserver les identifiants tels qu’ils sont saisis.
# Les années et les dates seront converties explicitement dans les tables de sortie.
brut = pd.read_csv(os.path.join(D, "bornes_du_gerant.csv"), dtype=str)


def canon(titre):
    """Rapproche les écritures connues d’un même titre dans l’inventaire."""
    t = titre.strip()
    # La clé de comparaison absorbe les écarts de casse, d’espace et de ponctuation.
    # Le dictionnaire exprime les équivalences métier, comme « Street Fighter 2 » et « Street Fighter II ».
    cle = re.sub(r"[^a-z0-9]", "", t.lower())
    officiels = {
        "pacman": "Pac-Man",
        "streetfighter2": "Street Fighter II",
        "streetfighterii": "Street Fighter II",
        "mortalcombat": "Mortal Kombat",
        "mortalkombat": "Mortal Kombat",
        "daytona": "Daytona USA",
        "daytonausa": "Daytona USA",
        "donkeykong": "Donkey Kong",
        "bubblebobble": "Bubble Bobble",
        "metalslug": "Metal Slug",
        "bomberman": "Bomberman",
    }
    # Un titre absent du dictionnaire conserve son libellé, par exemple un titre de suite distinct.
    return officiels.get(cle, t)


# Appliquer cette règle avant de dédupliquer pour regrouper les variantes d’un même jeu.
brut["jeu"] = brut["jeu"].map(canon)

# Expert 1.5. Rapprocher les éditeurs par leur nom indépendamment de la casse.
# Réutiliser une graphie observée, comme « Sega ». Un sigle seul, comme SNK, garde sa casse.
editeurs = brut["editeur"].str.strip()
formes = editeurs[editeurs.ne(editeurs.str.upper())]
formes_editeur = {nom.casefold(): nom for nom in formes}
brut["editeur"] = editeurs.str.casefold().map(formes_editeur).fillna(editeurs)

# Dans ce jeu de données, le nom identifie le bar. L’adresse est un attribut du bar.
# Garder les deux graphies de Batignolles pour l’audit et retenir la première comme référence de travail.
adresses = brut[["bar", "adresse_bar"]].drop_duplicates()
variantes = adresses[adresses.duplicated(subset="bar", keep=False)]
bar = adresses.drop_duplicates(subset="bar").sort_values("bar").reset_index(drop=True)
# Attribuer une clé technique après le tri pour obtenir les mêmes identifiants à chaque rejeu du fichier.
bar.insert(0, "bar_id", [f"BAR-{i}" for i in range(1, len(bar) + 1)])
bar.columns = ["bar_id", "nom", "adresse"]

# Le titre canonique identifie un jeu dans le lab. L’année, l’éditeur et le genre décrivent ce jeu.
# La table des bornes pourra réutiliser sa clé, quel que soit le nombre de machines où il est installé.
jeu = brut[["jeu", "annee_sortie", "editeur", "genre"]].drop_duplicates(subset="jeu")
jeu = jeu.sort_values("jeu").reset_index(drop=True)
jeu.insert(0, "jeu_id", [f"JEU-{i:02d}" for i in range(1, len(jeu) + 1)])
jeu = jeu.rename(columns={"jeu": "titre"})
jeu["annee_sortie"] = pd.to_numeric(jeu["annee_sortie"])

# Partir d’une ligne par borne du fichier brut et conserver son identifiant métier.
# La jointure gauche garde chaque borne visible. many_to_one exige l’unicité des clés du côté bar et jeu.
borne = brut[["borne", "bar", "jeu", "installee_le"]].merge(
    bar[["nom", "bar_id"]], left_on="bar", right_on="nom", how="left", validate="many_to_one"
)
borne = borne.merge(
    jeu[["titre", "jeu_id"]], left_on="jeu", right_on="titre", how="left", validate="many_to_one"
)
# Toute clé manquante révèle un rattachement incomplet et doit arrêter la production des rendus.
if borne[["bar_id", "jeu_id"]].isna().any().any():
    raise ValueError("Au moins une borne n’a pas de référence de bar ou de jeu.")
# Le format d’entrée explicite distingue jour et mois. La sortie ISO se trie dans l’ordre des dates.
borne["installee_le"] = pd.to_datetime(borne["installee_le"], format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
borne = borne[["borne", "bar_id", "jeu_id", "installee_le"]].rename(columns={"borne": "borne_id"})
borne = borne.sort_values("borne_id")

# Expert 1.5. Chaque partie exige une borne. Une carte vide devient NULL et représente une partie anonyme.
# La référence vers un joueur connu reste contrôlée quand une carte est renseignée.
joueur = pd.read_csv(os.path.join(D, "joueurs.csv"), dtype=str)
partie = pd.read_csv(os.path.join(D, "parties_propres_novembre.csv"), dtype={"carte": str})
partie = partie[["horodatage", "borne_id", "carte", "credits", "score"]]

os.makedirs(R, exist_ok=True)
tables = {"bar": bar, "jeu": jeu, "borne": borne}

# Construire les rendus à part pour conserver une version valide si le chargement échoue.
with TemporaryDirectory(dir=R) as preparation:
    with closing(sqlite3.connect(os.path.join(preparation, "pixel.db"))) as db:
        # Activer le contrôle des clés étrangères sur cette connexion SQLite.
        # NOT NULL impose un identifiant présent sur les clés primaires texte. CHECK fixe la plage de crédits.
        db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE bar (
                bar_id TEXT PRIMARY KEY NOT NULL,
                nom TEXT NOT NULL UNIQUE,
                adresse TEXT
            );
            CREATE TABLE jeu (
                jeu_id TEXT PRIMARY KEY NOT NULL,
                titre TEXT NOT NULL UNIQUE,
                annee_sortie INTEGER,
                editeur TEXT,
                genre TEXT
            );
            CREATE TABLE borne (
                borne_id TEXT PRIMARY KEY NOT NULL,
                bar_id TEXT NOT NULL REFERENCES bar(bar_id),
                jeu_id TEXT NOT NULL REFERENCES jeu(jeu_id),
                installee_le TEXT NOT NULL
            );
            CREATE TABLE joueur (
                carte TEXT PRIMARY KEY NOT NULL,
                pseudo TEXT,
                ville TEXT,
                inscription TEXT,
                niveau TEXT
            );
            CREATE TABLE partie (
                partie_id INTEGER PRIMARY KEY,
                horodatage TEXT NOT NULL,
                borne_id TEXT NOT NULL REFERENCES borne(borne_id),
                carte TEXT REFERENCES joueur(carte),
                credits INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 20),
                score INTEGER
            );
        """)
        # Définir les contraintes avec le DDL avant tout chargement pandas.
        # Charger les tables référencées avant borne et partie pour valider chaque clé étrangère à l’insertion.
        for nom, table in tables.items():
            table.to_sql(nom, db, if_exists="append", index=False)
            table.to_csv(os.path.join(preparation, f"{nom}.csv"), index=False)
        joueur.to_sql("joueur", db, if_exists="append", index=False)
        partie.to_sql("partie", db, if_exists="append", index=False)

        # LEFT JOIN conserve aussi un bar sans borne. COUNT(borne_id) ignore sa valeur NULL et donne zéro.
        # Trier par effectif décroissant, puis par nom pour départager les ex æquo.
        effectifs = db.execute("""
            SELECT bar.nom, COUNT(borne.borne_id) AS effectif
            FROM bar LEFT JOIN borne USING (bar_id)
            GROUP BY bar.bar_id, bar.nom
            ORDER BY effectif DESC, bar.nom
        """).fetchall()
        # Le genre demandé est celui des bornes installées. Chaque borne compte une fois dans son genre.
        genre = db.execute("""
            SELECT jeu.genre
            FROM borne JOIN jeu USING (jeu_id)
            GROUP BY jeu.genre
            ORDER BY COUNT(*) DESC, jeu.genre
            LIMIT 1
        """).fetchone()[0]
        reponses = {
            "nb_jeux": db.execute("SELECT COUNT(*) FROM jeu").fetchone()[0],
            "bar_le_plus_equipe": effectifs[0][0],
            "genre_le_plus_present": genre,
        }

    with open(os.path.join(preparation, "j1_reponses.json"), "w", encoding="utf-8") as sortie:
        json.dump(reponses, sortie, ensure_ascii=False, indent=2)
        sortie.write("\n")

    # Mettre les fichiers en place une fois les chargements et le calcul des réponses réussis.
    for fichier in os.listdir(preparation):
        os.replace(os.path.join(preparation, fichier), os.path.join(R, fichier))

if not variantes.empty:
    print("Variantes d’adresse à vérifier")
    print(variantes.to_string(index=False))
print(f"Inventaire : {len(bar)} bars, {len(jeu)} jeux, {len(borne)} bornes.")
for nom, effectif in effectifs:
    print(f"{nom} : {effectif} bornes")
print(reponses)
