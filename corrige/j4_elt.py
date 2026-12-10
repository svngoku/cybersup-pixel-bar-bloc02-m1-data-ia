"""Corrigé J4 du chargement ELT et de l’historisation, à lancer sur une copie de J2."""
import csv, json, os, sqlite3, sys
from datetime import datetime

BASE = os.environ.get("LAB", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")
# Le lot officiel sert de cas de référence. Un chemin en premier argument permet
# de sélectionner un autre fichier avec le même schéma.
FICHIER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, "increment_2026-11-30.csv")

# 1. Partir de l’entrepôt J2. Le staging conserve les champs du fichier en texte.
# Le journal enregistre une ligne par passage arrivé à l’écriture du statut ok.
db = sqlite3.connect(os.path.join(R, "entrepot.db"))
db.executescript("""
CREATE TABLE IF NOT EXISTS stg_parties (lot TEXT, horodatage TEXT, borne_id TEXT, carte_fidelite TEXT, credits TEXT, score TEXT);
CREATE TABLE IF NOT EXISTS journal_chargement (lot TEXT, debut TEXT, fin TEXT, lignes_lues INTEGER, lignes_inserees INTEGER, statut TEXT);
""")
lot = os.path.basename(FICHIER)
debut = datetime.now().isoformat(timespec="seconds")

# Extraire puis charger le brut dans SQLite. Remplacer les lignes du seul lot
# courant garde les autres lots disponibles. Les deux répétitions restent en staging.
db.execute("DELETE FROM stg_parties WHERE lot = ?", (lot,))
with open(FICHIER, encoding="utf-8") as f:
    lignes = [(lot, r["horodatage"], r["borne_id"], r["carte_fidelite"], r["credits"], r["score"]) for r in csv.DictReader(f)]
db.executemany("INSERT INTO stg_parties VALUES (?, ?, ?, ?, ?, ?)", lignes)

# 2. Transformer dans SQLite. strftime construit la clé de jour issue
# de l’horodatage, puis time conserve l’heure. Les dates existantes restent en place.
# La jointure sur la borne fournit sa clé technique. La jointure gauche sur la
# carte permet à COALESCE de retrouver la clé 0 si aucun joueur ne correspond.
# DISTINCT retire les répétitions identiques du lot transformé. NOT EXISTS écarte
# une clé déjà chargée, sur date, heure, borne et score.
# Dans le mode du kit, executescript valide le staging avant ces requêtes.
# Les faits peuvent être validés avant que la ligne du journal soit écrite.
avant = db.execute("SELECT COUNT(*) FROM fait_partie").fetchone()[0]
db.executescript(f"""
INSERT OR IGNORE INTO dim_date (date_id, date, jour_semaine, est_weekend, semaine, mois)
SELECT DISTINCT CAST(strftime('%Y%m%d', horodatage) AS INTEGER), date(horodatage),
       CASE strftime('%w', horodatage) WHEN '0' THEN 'dimanche' WHEN '1' THEN 'lundi' WHEN '2' THEN 'mardi'
            WHEN '3' THEN 'mercredi' WHEN '4' THEN 'jeudi' WHEN '5' THEN 'vendredi' ELSE 'samedi' END,
       strftime('%w', horodatage) IN ('0', '6'), CAST(strftime('%W', horodatage) AS INTEGER), strftime('%Y-%m', horodatage)
FROM stg_parties WHERE lot = '{lot}';

INSERT INTO fait_partie (date_id, heure, borne_key, joueur_key, credits, score)
SELECT DISTINCT CAST(strftime('%Y%m%d', s.horodatage) AS INTEGER), time(s.horodatage), b.borne_key,
       COALESCE(j.joueur_key, 0), CAST(s.credits AS INTEGER), CAST(s.score AS INTEGER)
FROM stg_parties s
JOIN dim_borne b ON b.borne_id = UPPER(TRIM(s.borne_id))
LEFT JOIN dim_joueur j ON j.carte = NULLIF(TRIM(s.carte_fidelite), '')
WHERE s.lot = '{lot}'
  AND NOT EXISTS (SELECT 1 FROM fait_partie f
                  WHERE f.date_id = CAST(strftime('%Y%m%d', s.horodatage) AS INTEGER) AND f.heure = time(s.horodatage)
                    AND f.borne_key = b.borne_key AND f.score = CAST(s.score AS INTEGER));
""")
# 3. Journaliser les compteurs. len(lignes) inclut les répétitions reçues.
# La différence de taille de la cible mesure les insertions de ce passage.
# Au rejeu, la cible conserve ses faits et le journal gagne une trace 80 lues, 0 insérée.
apres = db.execute("SELECT COUNT(*) FROM fait_partie").fetchone()[0]
db.execute("INSERT INTO journal_chargement VALUES (?, ?, ?, ?, ?, 'ok')",
           (lot, debut, datetime.now().isoformat(timespec="seconds"), len(lignes), apres - avant))
db.commit()
print("lot %s : %d lignes lues, %d insérées, fait_partie = %d" % (lot, len(lignes), apres - avant, apres))

# Le CA se calcule sur la date de jeu et inclut les faits de J2 et du lot incrémental.
# La première ligne du journal pour ce lot garde le compteur du premier passage.
ca = db.execute("SELECT SUM(credits) FROM fait_partie WHERE date_id = 20261130").fetchone()[0]
json.dump({"ca_30_novembre": ca, "lignes_inserees_premier_passage":
           db.execute("SELECT lignes_inserees FROM journal_chargement WHERE lot = ? ORDER BY rowid LIMIT 1", (lot,)).fetchone()[0]},
          open(os.path.join(R, "j4_reponses.json"), "w", encoding="utf-8"), indent=2)

# 4. Reconstruire l’historique de type 2 à partir des deux CSV du labo.
# Une version initiale commence à l’inscription. Chaque changement du jeu
# de données ouvre une nouvelle version au jour d’effet et ferme l’ancienne
# ce même jour. Le 31 décembre 9999 représente une fin encore inconnue.
db.executescript("""
DROP TABLE IF EXISTS dim_joueur_historique;
CREATE TABLE dim_joueur_historique (version_key INTEGER PRIMARY KEY, carte TEXT, niveau TEXT, date_debut TEXT, date_fin TEXT, est_courant INTEGER);
DROP TABLE IF EXISTS stg_changements;
CREATE TABLE stg_changements (carte TEXT, nouveau_niveau TEXT, date_effet TEXT);
""")
with open(os.path.join(D, "joueurs_changements_niveau.csv"), encoding="utf-8") as f:
    db.executemany("INSERT INTO stg_changements VALUES (?, ?, ?)", [(r["carte"], r["nouveau_niveau"], r["date_effet"]) for r in csv.DictReader(f)])
with open(os.path.join(D, "joueurs.csv"), encoding="utf-8") as f:
    db.executemany("INSERT INTO dim_joueur_historique (carte, niveau, date_debut, date_fin, est_courant) VALUES (?, ?, ?, '9999-12-31', 1)",
                   [(r["carte"], r["niveau"], r["inscription"]) for r in csv.DictReader(f)])
db.executescript("""
INSERT INTO dim_joueur_historique (carte, niveau, date_debut, date_fin, est_courant)
SELECT carte, nouveau_niveau, date_effet, '9999-12-31', 1 FROM stg_changements;
UPDATE dim_joueur_historique SET date_fin = (SELECT c.date_effet FROM stg_changements c WHERE c.carte = dim_joueur_historique.carte), est_courant = 0
WHERE est_courant = 1 AND carte IN (SELECT carte FROM stg_changements)
  AND date_debut < (SELECT c.date_effet FROM stg_changements c WHERE c.carte = dim_joueur_historique.carte);
""")
db.commit()
# La date de jeu identifie la version selon [date_debut, date_fin[. La date
# d’effet appartient à la nouvelle version. Le filtre or s’applique à ce niveau
# historique pour que les crédits reflètent le niveau au moment de la partie.
ca_or = db.execute("""
SELECT SUM(f.credits) FROM fait_partie f
JOIN dim_joueur j ON j.joueur_key = f.joueur_key
JOIN dim_date d ON d.date_id = f.date_id
JOIN dim_joueur_historique h ON h.carte = j.carte AND d.date >= h.date_debut AND d.date < h.date_fin
WHERE h.niveau = 'or'""").fetchone()[0]
# 5. Expert. Consulter le schéma avant ALTER TABLE pour ajouter la colonne une
# seule fois. La sous-requête corrélée retrouve la version propre à chaque fait.
# COALESCE remplit 0 quand aucun intervalle ne correspond. Ce marqueur représente
# les anonymes dans le labo. Contrôler que chaque fait avec carte a une seule
# correspondance positive pour repérer les trous ou chevauchements d’intervalle.
# L’historique est reconstruit par le script. Réattribuer les clés après chaque lot.
cols = [r[1] for r in db.execute("PRAGMA table_info(fait_partie)")]
if "joueur_version_key" not in cols:
    db.execute("ALTER TABLE fait_partie ADD COLUMN joueur_version_key INTEGER")
db.execute("""UPDATE fait_partie SET joueur_version_key = COALESCE((
    SELECT h.version_key FROM dim_joueur j JOIN dim_date d ON d.date_id = fait_partie.date_id
    JOIN dim_joueur_historique h ON h.carte = j.carte AND d.date >= h.date_debut AND d.date < h.date_fin
    WHERE j.joueur_key = fait_partie.joueur_key), 0)""")
db.commit()
# Compléter les mesures déjà écrites, puis laisser le vérificateur contrôler
# les réponses JSON et l’état des tables SQLite.
rep = json.load(open(os.path.join(R, "j4_reponses.json"), encoding="utf-8"))
rep["ca_or_historique"] = ca_or
json.dump(rep, open(os.path.join(R, "j4_reponses.json"), "w", encoding="utf-8"), indent=2)
print("historique :", db.execute("SELECT COUNT(*) FROM dim_joueur_historique").fetchone()[0], "versions, CA niveau or au moment de la partie =", ca_or)
