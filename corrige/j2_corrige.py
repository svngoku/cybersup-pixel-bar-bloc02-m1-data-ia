"""Corrigé J2 : une ligne par partie jouée. À exécuter depuis une copie du lab avec les rendus J1."""
import json, os, sqlite3
import pandas as pd

# Les trois CSV produits en J1 décrivent les bornes, leurs bars et leurs jeux.
BASE = os.environ.get("LAB", os.getcwd())
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

# Une carte vide a un sens métier. La conserver pour la rattacher au membre ANONYME.
parties = pd.read_csv(os.path.join(D, "parties_propres_novembre.csv"), dtype={"carte": str}, keep_default_na=False)
joueurs = pd.read_csv(os.path.join(D, "joueurs.csv"), dtype=str)
bar = pd.read_csv(os.path.join(R, "bar.csv"), dtype=str)
jeu = pd.read_csv(os.path.join(R, "jeu.csv"), dtype=str)
borne = pd.read_csv(os.path.join(R, "borne.csv"), dtype=str)

# Repartir d’une base de démonstration J2, qui sera recréée à chaque exécution.
chemin = os.path.join(R, "entrepot.db")
if os.path.exists(chemin):
    os.remove(chemin)
db = sqlite3.connect(chemin)
db.executescript("""
PRAGMA foreign_keys = ON;
CREATE TABLE dim_date (date_id INTEGER PRIMARY KEY, date TEXT, jour_semaine TEXT, est_weekend INTEGER, semaine INTEGER, mois TEXT);
CREATE TABLE dim_borne (borne_key INTEGER PRIMARY KEY, borne_id TEXT UNIQUE, bar TEXT, jeu TEXT, genre TEXT, editeur TEXT);
CREATE TABLE dim_joueur (joueur_key INTEGER PRIMARY KEY, carte TEXT UNIQUE, pseudo TEXT, ville TEXT, niveau TEXT);
CREATE TABLE fait_partie (
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id),
    heure TEXT,
    borne_key INTEGER NOT NULL REFERENCES dim_borne(borne_key),
    joueur_key INTEGER NOT NULL REFERENCES dim_joueur(joueur_key),
    credits INTEGER,
    score INTEGER
);
""")

# Une ligne par jour. La clé AAAAMMJJ vient de la date, le calendrier sert aux regroupements.
jours = pd.date_range("2026-11-01", "2026-12-31", freq="D")
dim_date = pd.DataFrame({"date_id": jours.strftime("%Y%m%d").astype(int), "date": jours.strftime("%Y-%m-%d"),
                         "jour_semaine": [JOURS[d.weekday()] for d in jours], "est_weekend": [int(d.weekday() >= 5) for d in jours],
                         "semaine": [d.isocalendar()[1] for d in jours], "mois": jours.strftime("%Y-%m")})
dim_date.to_sql("dim_date", db, if_exists="append", index=False)

# Réunir le bar et le jeu dans la dimension borne pour les analyses.
b = borne.merge(bar, on="bar_id", validate="many_to_one")
b = b.merge(jeu, on="jeu_id", validate="many_to_one")
if len(b) != len(borne):
    raise ValueError("Des bornes de J1 ont perdu leur bar ou leur jeu lors de la jointure.")
dim_borne = pd.DataFrame({"borne_key": range(1, len(b) + 1), "borne_id": b["borne_id"], "bar": b["nom"], "jeu": b["titre"], "genre": b["genre"], "editeur": b["editeur"]})
dim_borne.to_sql("dim_borne", db, if_exists="append", index=False)

# Insérer ANONYME en premier pour lui attribuer la clé 0 et garder ses parties dans les totaux.
dim_joueur = pd.concat([pd.DataFrame([{"carte": "ANONYME", "pseudo": "Joueur sans carte", "ville": "inconnue", "niveau": "aucun"}]),
                        joueurs[["carte", "pseudo", "ville", "niveau"]]], ignore_index=True)
dim_joueur.insert(0, "joueur_key", range(0, len(dim_joueur)))
dim_joueur.to_sql("dim_joueur", db, if_exists="append", index=False)

# Garder les événements détaillés. Le regroupement se fait ensuite dans les requêtes.
f = parties.copy()
f["date_id"] = f["horodatage"].str[:10].str.replace("-", "").astype(int)
f["heure"] = f["horodatage"].str[11:]
f["carte"] = f["carte"].replace("", "ANONYME")
# many_to_one contrôle l’unicité à droite. Avec ces jointures internes, comparer les effectifs
# permet aussi de détecter les lignes écartées par une clé sans correspondance.
f = f.merge(dim_borne[["borne_key", "borne_id"]], on="borne_id", validate="many_to_one")
f = f.merge(dim_joueur[["joueur_key", "carte"]], on="carte", validate="many_to_one")
if len(f) != len(parties):
    raise ValueError("Des parties ont perdu leur borne ou leur joueur lors de la jointure.")
f[["date_id", "heure", "borne_key", "joueur_key", "credits", "score"]].to_sql("fait_partie", db, if_exists="append", index=False)
db.commit()

q = lambda s: db.execute(s).fetchone()[0]
# SUM(credits) compare le CA jeux avec la convention du lab. COUNT(*) mesure le nombre de parties.
# Pour classer les niveaux, écarter ANONYME. Pour son pourcentage, compter toutes les parties.
reponses = {
    "ca_total": q("SELECT SUM(credits) FROM fait_partie"),
    "jeu_le_plus_rentable": q("SELECT b.jeu FROM fait_partie f JOIN dim_borne b USING(borne_key) GROUP BY b.jeu ORDER BY SUM(credits) DESC LIMIT 1"),
    "jour_le_plus_rentable": q("SELECT d.jour_semaine FROM fait_partie f JOIN dim_date d USING(date_id) GROUP BY d.jour_semaine ORDER BY SUM(credits) DESC LIMIT 1"),
    "niveau_le_plus_rentable": q("SELECT j.niveau FROM fait_partie f JOIN dim_joueur j USING(joueur_key) WHERE f.joueur_key <> 0 GROUP BY j.niveau ORDER BY SUM(credits) DESC LIMIT 1"),
    "part_anonyme_pct": round(q("SELECT 100.0 * SUM(joueur_key = 0) / COUNT(*) FROM fait_partie"), 1),
    "heure_de_pointe": q("SELECT CAST(substr(heure, 1, 2) AS INTEGER) FROM fait_partie GROUP BY 1 ORDER BY SUM(credits) DESC LIMIT 1"),
    "credits_moyens_partie_weekend": round(q("SELECT AVG(credits) FROM fait_partie JOIN dim_date USING(date_id) WHERE est_weekend = 1"), 2),
}
# La vue agrège au grain bar × jour. Son total doit retrouver celui de fait_partie.
db.execute("""CREATE VIEW v_ca_bar_jour AS
SELECT b.bar, f.date_id, SUM(f.credits) AS ca FROM fait_partie f JOIN dim_borne b USING(borne_key) GROUP BY b.bar, f.date_id""")
db.commit()
json.dump(reponses, open(os.path.join(R, "j2_reponses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(q("SELECT COUNT(*) FROM fait_partie"), reponses)
