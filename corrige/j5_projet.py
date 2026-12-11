"""Projet Happy Hour. Les deux faits partagent dim_date et se comparent par bar."""
import json, os, sqlite3
import pandas as pd

BASE = os.environ.get("LAB", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")
db = sqlite3.connect(os.path.join(R, "entrepot.db"))
db.executescript("""
DROP TABLE IF EXISTS fait_vente;
DROP TABLE IF EXISTS dim_bar;
CREATE TABLE dim_bar (bar_key INTEGER PRIMARY KEY, nom TEXT UNIQUE);
INSERT INTO dim_bar (nom) SELECT DISTINCT bar FROM dim_borne ORDER BY bar;
CREATE TABLE fait_vente (date_id INTEGER REFERENCES dim_date(date_id), heure TEXT,
                         bar_key INTEGER REFERENCES dim_bar(bar_key), produit TEXT, quantite INTEGER, montant REAL);
""")
v = pd.read_csv(os.path.join(D, "ventes_bar.csv"))
v["date_id"] = v["horodatage"].str[:10].str.replace("-", "").astype(int)
v["heure"] = v["horodatage"].str[11:]
v["montant"] = v["quantite"] * v["prix_unitaire"]
v = v.merge(pd.read_sql("SELECT bar_key, nom AS bar FROM dim_bar", db), on="bar")
v[["date_id", "heure", "bar_key", "produit", "quantite", "montant"]].to_sql("fait_vente", db, if_exists="append", index=False)
db.commit()

q = lambda s: db.execute(s).fetchone()[0]
ratio = """
WITH jeux AS (SELECT b.bar, SUM(f.credits) AS ca FROM fait_partie f JOIN dim_borne b USING(borne_key)
              WHERE f.date_id BETWEEN 20261102 AND 20261129 GROUP BY b.bar),
     boissons AS (SELECT d.nom AS bar, SUM(v.montant) AS ca FROM fait_vente v JOIN dim_bar d USING(bar_key)
                  WHERE v.date_id BETWEEN 20261102 AND 20261129 GROUP BY d.nom)
SELECT jeux.bar FROM jeux JOIN boissons USING(bar) ORDER BY boissons.ca / jeux.ca DESC LIMIT 1"""
rep = {"ca_boissons_total": round(q("SELECT SUM(montant) FROM fait_vente"), 2),
       "produit_star": q("SELECT produit FROM fait_vente GROUP BY produit ORDER BY SUM(montant) DESC LIMIT 1"),
       "bar_meilleur_ratio": q(ratio),
       "ratio_pigalle_samedi": round(q("""
           SELECT (SELECT SUM(v.montant) FROM fait_vente v JOIN dim_bar b USING(bar_key) JOIN dim_date d USING(date_id)
                   WHERE b.nom = 'Pixel Bar Pigalle' AND d.jour_semaine = 'samedi' AND v.date_id <= 20261129)
                / (SELECT SUM(f.credits) FROM fait_partie f JOIN dim_borne b USING(borne_key) JOIN dim_date d USING(date_id)
                   WHERE b.bar = 'Pixel Bar Pigalle' AND d.jour_semaine = 'samedi' AND f.date_id <= 20261129)"""), 2),
       "part_boissons_18h_20h_pct": round(q("SELECT 100.0 * SUM(CASE WHEN heure >= '18:00' AND heure < '20:00' THEN montant END) / SUM(montant) FROM fait_vente"), 1)}
json.dump(rep, open(os.path.join(R, "j5_reponses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"lignes_vente": q("SELECT COUNT(*) FROM fait_vente"), **rep}, ensure_ascii=False))
