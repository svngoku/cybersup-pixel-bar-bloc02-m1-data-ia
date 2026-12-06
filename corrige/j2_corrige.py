"""Corrigé J2 : l'entrepôt en étoile « Le Hall des Scores » (grain : une partie)."""
import json, os, sqlite3
import pandas as pd

BASE = os.environ.get("LAB", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

parties = pd.read_csv(os.path.join(D, "parties_propres_novembre.csv"), dtype={"carte": str}, keep_default_na=False)
joueurs = pd.read_csv(os.path.join(D, "joueurs.csv"), dtype=str)
bar = pd.read_csv(os.path.join(R, "bar.csv"), dtype=str)
jeu = pd.read_csv(os.path.join(R, "jeu.csv"), dtype=str)
borne = pd.read_csv(os.path.join(R, "borne.csv"), dtype=str)

chemin = os.path.join(R, "entrepot.db")
if os.path.exists(chemin):
    os.remove(chemin)
db = sqlite3.connect(chemin)
db.executescript("""
CREATE TABLE dim_date (date_id INTEGER PRIMARY KEY, date TEXT, jour_semaine TEXT, est_weekend INTEGER, semaine INTEGER, mois TEXT);
CREATE TABLE dim_borne (borne_key INTEGER PRIMARY KEY, borne_id TEXT UNIQUE, bar TEXT, jeu TEXT, genre TEXT, editeur TEXT);
CREATE TABLE dim_joueur (joueur_key INTEGER PRIMARY KEY, carte TEXT UNIQUE, pseudo TEXT, ville TEXT, niveau TEXT);
CREATE TABLE fait_partie (date_id INTEGER REFERENCES dim_date(date_id), heure TEXT,
                          borne_key INTEGER REFERENCES dim_borne(borne_key),
                          joueur_key INTEGER REFERENCES dim_joueur(joueur_key),
                          credits INTEGER, score INTEGER);
""")

jours = pd.date_range("2026-11-01", "2026-12-31", freq="D")
dim_date = pd.DataFrame({"date_id": jours.strftime("%Y%m%d").astype(int), "date": jours.strftime("%Y-%m-%d"),
                         "jour_semaine": [JOURS[d.weekday()] for d in jours], "est_weekend": [int(d.weekday() >= 5) for d in jours],
                         "semaine": [d.isocalendar()[1] for d in jours], "mois": jours.strftime("%Y-%m")})
dim_date.to_sql("dim_date", db, if_exists="append", index=False)

b = borne.merge(bar, on="bar_id").merge(jeu, on="jeu_id")
dim_borne = pd.DataFrame({"borne_key": range(1, len(b) + 1), "borne_id": b["borne_id"], "bar": b["nom"], "jeu": b["titre"], "genre": b["genre"], "editeur": b["editeur"]})
dim_borne.to_sql("dim_borne", db, if_exists="append", index=False)

dim_joueur = pd.concat([pd.DataFrame([{"carte": "ANONYME", "pseudo": "Joueur sans carte", "ville": "inconnue", "niveau": "aucun"}]),
                        joueurs[["carte", "pseudo", "ville", "niveau"]]], ignore_index=True)
dim_joueur.insert(0, "joueur_key", range(0, len(dim_joueur)))
dim_joueur.to_sql("dim_joueur", db, if_exists="append", index=False)

f = parties.copy()
f["date_id"] = f["horodatage"].str[:10].str.replace("-", "").astype(int)
f["heure"] = f["horodatage"].str[11:]
f["carte"] = f["carte"].replace("", "ANONYME")
f = f.merge(dim_borne[["borne_key", "borne_id"]], on="borne_id").merge(dim_joueur[["joueur_key", "carte"]], on="carte")
f[["date_id", "heure", "borne_key", "joueur_key", "credits", "score"]].to_sql("fait_partie", db, if_exists="append", index=False)
db.commit()

q = lambda s: db.execute(s).fetchone()[0]
reponses = {
    "ca_total": q("SELECT SUM(credits) FROM fait_partie"),
    "jeu_le_plus_rentable": q("SELECT b.jeu FROM fait_partie f JOIN dim_borne b USING(borne_key) GROUP BY b.jeu ORDER BY SUM(credits) DESC LIMIT 1"),
    "jour_le_plus_rentable": q("SELECT d.jour_semaine FROM fait_partie f JOIN dim_date d USING(date_id) GROUP BY d.jour_semaine ORDER BY SUM(credits) DESC LIMIT 1"),
    "niveau_le_plus_rentable": q("SELECT j.niveau FROM fait_partie f JOIN dim_joueur j USING(joueur_key) WHERE f.joueur_key <> 0 GROUP BY j.niveau ORDER BY SUM(credits) DESC LIMIT 1"),
    "part_anonyme_pct": round(q("SELECT 100.0 * SUM(joueur_key = 0) / COUNT(*) FROM fait_partie"), 1),
    "heure_de_pointe": q("SELECT CAST(substr(heure, 1, 2) AS INTEGER) FROM fait_partie GROUP BY 1 ORDER BY SUM(credits) DESC LIMIT 1"),
    "credits_moyens_partie_weekend": round(q("SELECT AVG(credits) FROM fait_partie JOIN dim_date USING(date_id) WHERE est_weekend = 1"), 2),
}
db.execute("""CREATE VIEW v_ca_bar_jour AS
SELECT b.bar, f.date_id, SUM(f.credits) AS ca FROM fait_partie f JOIN dim_borne b USING(borne_key) GROUP BY b.bar, f.date_id""")
db.commit()
json.dump(reponses, open(os.path.join(R, "j2_reponses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(q("SELECT COUNT(*) FROM fait_partie"), reponses)
