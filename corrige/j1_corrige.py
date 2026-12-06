"""Corrigé J1 : du fichier bricolé du gérant à un modèle relationnel normalisé (3NF)."""
import json, os, re, sqlite3
import pandas as pd

BASE = os.environ.get("LAB", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")

brut = pd.read_csv(os.path.join(D, "bornes_du_gerant.csv"), dtype=str)

def canon(titre):
    t = titre.strip()
    cle = re.sub(r"[^a-z0-9]", "", t.lower())
    return {"pacman": "Pac-Man", "streetfighter2": "Street Fighter II", "streetfighterii": "Street Fighter II",
            "mortalcombat": "Mortal Kombat", "mortalkombat": "Mortal Kombat", "donkeykong": "Donkey Kong",
            "bubblebobble": "Bubble Bobble", "daytona": "Daytona USA", "daytonausa": "Daytona USA",
            "metalslug": "Metal Slug", "bomberman": "Bomberman"}.get(cle, t)

brut["jeu"] = brut["jeu"].map(canon)
# niveau expert : un éditeur écrit en majuscules par le gérant reprend la forme « normale » quand elle existe
forme = brut[brut["editeur"] != brut["editeur"].str.upper()].groupby("jeu")["editeur"].first()
brut["editeur"] = brut["jeu"].map(forme).fillna(brut["editeur"])

bar = brut[["bar", "adresse_bar"]].drop_duplicates(subset="bar").sort_values("bar").reset_index(drop=True)
bar.insert(0, "bar_id", ["BAR-%d" % (i + 1) for i in range(len(bar))])
bar.columns = ["bar_id", "nom", "adresse"]

jeu = brut[["jeu", "annee_sortie", "editeur", "genre"]].drop_duplicates(subset="jeu").sort_values("jeu").reset_index(drop=True)
jeu.insert(0, "jeu_id", ["JEU-%02d" % (i + 1) for i in range(len(jeu))])
jeu.columns = ["jeu_id", "titre", "annee_sortie", "editeur", "genre"]

borne = brut.merge(bar, left_on="bar", right_on="nom").merge(jeu, left_on="jeu", right_on="titre")
borne["installee_le"] = pd.to_datetime(borne["installee_le"], format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
borne = borne[["borne", "bar_id", "jeu_id", "installee_le"]].rename(columns={"borne": "borne_id"}).sort_values("borne_id")

os.makedirs(R, exist_ok=True)
bar.to_csv(os.path.join(R, "bar.csv"), index=False)
jeu.to_csv(os.path.join(R, "jeu.csv"), index=False)
borne.to_csv(os.path.join(R, "borne.csv"), index=False)

chemin = os.path.join(R, "pixel.db")
if os.path.exists(chemin):
    os.remove(chemin)
db = sqlite3.connect(chemin)
db.executescript("""
PRAGMA foreign_keys = ON;
CREATE TABLE bar  (bar_id TEXT PRIMARY KEY, nom TEXT NOT NULL, adresse TEXT);
CREATE TABLE jeu  (jeu_id TEXT PRIMARY KEY, titre TEXT NOT NULL UNIQUE, annee_sortie INTEGER, editeur TEXT, genre TEXT);
CREATE TABLE borne (borne_id TEXT PRIMARY KEY,
                    bar_id TEXT NOT NULL REFERENCES bar(bar_id),
                    jeu_id TEXT NOT NULL REFERENCES jeu(jeu_id),
                    installee_le TEXT);
CREATE TABLE joueur (carte TEXT PRIMARY KEY, pseudo TEXT, ville TEXT, inscription TEXT, niveau TEXT);
CREATE TABLE partie (partie_id INTEGER PRIMARY KEY, horodatage TEXT NOT NULL,
                     borne_id TEXT NOT NULL REFERENCES borne(borne_id),
                     carte TEXT REFERENCES joueur(carte),
                     credits INTEGER CHECK (credits BETWEEN 1 AND 20), score INTEGER);
""")
bar.to_sql("bar", db, if_exists="append", index=False)
jeu.to_sql("jeu", db, if_exists="append", index=False)
borne.to_sql("borne", db, if_exists="append", index=False)
pd.read_csv(os.path.join(D, "joueurs.csv")).to_sql("joueur", db, if_exists="append", index=False)
p = pd.read_csv(os.path.join(D, "parties_propres_novembre.csv"), dtype={"carte": str})
p[["horodatage", "borne_id", "carte", "credits", "score"]].to_sql("partie", db, if_exists="append", index=False)
db.commit()

q = lambda s: db.execute(s).fetchone()[0]
reponses = {
    "nb_jeux": q("SELECT COUNT(*) FROM jeu"),
    "bar_le_plus_equipe": q("SELECT b.nom FROM borne x JOIN bar b USING(bar_id) GROUP BY b.nom ORDER BY COUNT(*) DESC LIMIT 1"),
    "genre_le_plus_present": q("SELECT j.genre FROM borne x JOIN jeu j USING(jeu_id) GROUP BY j.genre ORDER BY COUNT(*) DESC LIMIT 1"),
}
json.dump(reponses, open(os.path.join(R, "j1_reponses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(reponses)
