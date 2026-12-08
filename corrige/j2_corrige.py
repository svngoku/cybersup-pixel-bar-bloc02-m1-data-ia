"""Corrigé J2 : une ligne par partie jouée. À exécuter depuis une copie du lab avec les rendus J1."""
import json, os, sqlite3
import pandas as pd

# Depuis la racine du labo, donnees/ fournit les parties propres et les joueurs.
# Les trois CSV de rendus/ produits en J1 fournissent les références bar, jeu et borne.
# LAB permet de désigner une autre copie du labo pour reproduire le corrigé.
BASE = os.environ.get("LAB", os.getcwd())
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

# Lire la carte en texte pour préserver les identifiants. keep_default_na=False garde
# les cartes vides sous la forme "". Elles représentent une partie jouée sans carte.
parties = pd.read_csv(os.path.join(D, "parties_propres_novembre.csv"), dtype={"carte": str}, keep_default_na=False)
joueurs = pd.read_csv(os.path.join(D, "joueurs.csv"), dtype=str)
bar = pd.read_csv(os.path.join(R, "bar.csv"), dtype=str)
jeu = pd.read_csv(os.path.join(R, "jeu.csv"), dtype=str)
borne = pd.read_csv(os.path.join(R, "borne.csv"), dtype=str)

# Recréer l’entrepôt à chaque exécution pour repartir d’un état connu. Utiliser une
# copie du labo, car J4 et J5 enrichissent ce même fichier.
chemin = os.path.join(R, "entrepot.db")
if os.path.exists(chemin):
    os.remove(chemin)
db = sqlite3.connect(chemin)
# Définir les contraintes avant le chargement. PRAGMA active les clés étrangères
# sur cette connexion SQLite. REFERENCES exige une ligne existante dans la dimension.
# NOT NULL rend chacun des trois rattachements obligatoire, y compris pour ANONYME.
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

# 1. Construire le calendrier au grain d’un jour. La période du labo inclut aussi
# les dates sans partie. On fabrique la clé AAAAMMJJ avec la même règle dans le fait.
# weekday() numérote les jours de 0 (lundi) à 6 (dimanche), d’où le seuil 5.
jours = pd.date_range("2026-11-01", "2026-12-31", freq="D")
dim_date = pd.DataFrame({"date_id": jours.strftime("%Y%m%d").astype(int), "date": jours.strftime("%Y-%m-%d"),
                         "jour_semaine": [JOURS[d.weekday()] for d in jours], "est_weekend": [int(d.weekday() >= 5) for d in jours],
                         "semaine": [d.isocalendar()[1] for d in jours], "mois": jours.strftime("%Y-%m")})
# append remplit la table SQL déjà créée avec ses contraintes. index=False évite
# d’y ajouter l’index pandas, qui ne fait pas partie du modèle.
dim_date.to_sql("dim_date", db, if_exists="append", index=False)

# 2. Garder une ligne par borne. Plusieurs bornes peuvent partager un même bar
# ou un même jeu. Les deux jointures ramènent les libellés nécessaires aux analyses
# dans dim_borne. Cette dénormalisation évite de refaire ces jointures dans les rapports.
# many_to_one exige que la clé du côté droit soit unique. Une référence doublonnée
# pourrait multiplier les lignes de gauche et gonfler les totaux.
b = borne.merge(bar, on="bar_id", validate="many_to_one")
b = b.merge(jeu, on="jeu_id", validate="many_to_one")
if len(b) != len(borne):
    raise ValueError("Des bornes de J1 ont perdu leur bar ou leur jeu lors de la jointure.")
# borne_id reste le code d’inventaire utilisé pour le rapprochement. borne_key
# est la clé technique de l’entrepôt que l’on stockera dans le fait.
dim_borne = pd.DataFrame({"borne_key": range(1, len(b) + 1), "borne_id": b["borne_id"], "bar": b["nom"], "jeu": b["titre"], "genre": b["genre"], "editeur": b["editeur"]})
dim_borne.to_sql("dim_borne", db, if_exists="append", index=False)

# 3. Construire une ligne par carte connue et une ligne spéciale ANONYME.
# La placer en premier réserve la clé 0. Une partie sans carte garde ainsi
# un rattachement valide et contribue aux crédits et au nombre de parties.
dim_joueur = pd.concat([pd.DataFrame([{"carte": "ANONYME", "pseudo": "Joueur sans carte", "ville": "inconnue", "niveau": "aucun"}]),
                        joueurs[["carte", "pseudo", "ville", "niveau"]]], ignore_index=True)
dim_joueur.insert(0, "joueur_key", range(0, len(dim_joueur)))
dim_joueur.to_sql("dim_joueur", db, if_exists="append", index=False)

# 4. Charger le fait au grain d’une ligne par partie. On conserve les crédits
# et le score au niveau de l’événement. Les requêtes feront les agrégations.
f = parties.copy()
# Les horodatages du fichier propre sont déjà au format AAAA-MM-JJ HH:MM:SS.
# La date rejoint le calendrier. L’heure conserve le détail utile pour le pic horaire.
f["date_id"] = f["horodatage"].str[:10].str.replace("-", "").astype(int)
f["heure"] = f["horodatage"].str[11:]
# Seule une carte vide se rattache à ANONYME. Une carte renseignée mais absente
# de la dimension doit remonter comme un problème de référence.
f["carte"] = f["carte"].replace("", "ANONYME")
# Le fichier source porte borne_id et carte. On les utilise pour retrouver
# les clés techniques borne_key et joueur_key. many_to_one empêche la duplication.
# Une jointure interne écarte les lignes sans correspondance. Comparer les effectifs
# détecte ces pertes puisque chaque jointure peut produire au plus une ligne par partie.
f = f.merge(dim_borne[["borne_key", "borne_id"]], on="borne_id", validate="many_to_one")
f = f.merge(dim_joueur[["joueur_key", "carte"]], on="carte", validate="many_to_one")
if len(f) != len(parties):
    raise ValueError("Des parties ont perdu leur borne ou leur joueur lors de la jointure.")
# Le fait reçoit les clés, l’heure et les mesures. Les libellés restent dans les dimensions
# pour être réutilisés par les requêtes. SQLite vérifie aussi le rattachement au calendrier.
f[["date_id", "heure", "borne_key", "joueur_key", "credits", "score"]].to_sql(
  "fait_partie", db, if_exists="append", index=False
)
db.commit()

# 5. Produire les réponses attendues par le vérificateur.
# Chaque requête ci-dessous renvoie une seule valeur. q lit sa première ligne et colonne.
q = lambda s: db.execute(s).fetchone()[0]
reponses = {
    # SUM(credits) donne le CA jeux selon la convention du labo (1 crédit = 1 €).
    # COUNT(*) mesurerait le volume de parties, même si chacune rapporte des crédits différents.
    "ca_total": q("SELECT SUM(credits) FROM fait_partie"),
    # Regrouper les crédits des parties par titre de jeu, toutes bornes confondues.
    # Le tri décroissant par somme met le jeu qui rapporte le plus en première ligne.
    "jeu_le_plus_rentable": q("SELECT b.jeu FROM fait_partie f JOIN dim_borne b USING(borne_key) GROUP BY b.jeu ORDER BY SUM(credits) DESC LIMIT 1"),
    # Grouper par nom du jour additionne tous les samedis entre eux, puis tous
    # les dimanches, etc. Grouper par date_id produirait un total par date précise.
    "jour_le_plus_rentable": q("SELECT d.jour_semaine FROM fait_partie f JOIN dim_date d USING(date_id) GROUP BY d.jour_semaine ORDER BY SUM(credits) DESC LIMIT 1"),
    # Classer les niveaux des joueurs connus. Le membre ANONYME n’a pas de niveau.
    "niveau_le_plus_rentable": q("SELECT j.niveau FROM fait_partie f JOIN dim_joueur j USING(joueur_key) WHERE f.joueur_key <> 0 GROUP BY j.niveau ORDER BY SUM(credits) DESC LIMIT 1"),
    # SQLite traite l’expression joueur_key = 0 comme 1 si elle est vraie, 0 sinon.
    # La somme compte les parties anonymes. COUNT(*) garde toutes les parties au dénominateur.
    "part_anonyme_pct": round(q("SELECT 100.0 * SUM(joueur_key = 0) / COUNT(*) FROM fait_partie"), 1),
    # Expert. Extraire HH de HH:MM:SS, puis grouper par cette première colonne (GROUP BY 1).
    # Le pic est l’heure qui cumule le plus de crédits sur la période.
    "heure_de_pointe": q("SELECT CAST(substr(heure, 1, 2) AS INTEGER) FROM fait_partie GROUP BY 1 ORDER BY SUM(credits) DESC LIMIT 1"),
    # Filtrer les parties du week-end via le calendrier, puis faire la moyenne par partie.
    # Chaque partie a le même poids. Une moyenne des moyennes journalières pondérerait les jours.
    "credits_moyens_partie_weekend": round(q("SELECT AVG(credits) FROM fait_partie JOIN dim_date USING(date_id) WHERE est_weekend = 1"), 2),
}
# La vue enregistre la requête d’agrégation au grain d’une ligne par bar et par jour
# avec des parties. La somme de ca dans la vue doit retrouver la somme des crédits du fait.
db.execute("""CREATE VIEW v_ca_bar_jour AS
SELECT b.bar, f.date_id, SUM(f.credits) AS ca FROM fait_partie f JOIN dim_borne b USING(borne_key) GROUP BY b.bar, f.date_id""")
db.commit()
json.dump(reponses, open(os.path.join(R, "j2_reponses.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(q("SELECT COUNT(*) FROM fait_partie"), reponses)
