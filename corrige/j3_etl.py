"""Corrigé J3 de l’ETL des trois bars, à lancer sur une copie du labo."""
import json, os
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

# Le script est placé dans corrige/, un niveau sous la racine du labo. LAB permet
# de désigner une autre copie. donnees/ fournit les exports, rendus/ contient l’inventaire J1.
BASE = os.environ.get("LAB", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")
# Le schéma commun garde une ligne par partie et la provenance pour le bilan de qualité.
COLS = ["source", "horodatage", "borne_id", "carte", "credits", "score"]

def extraire():
    # 1. Lire chaque export avec ses propres conventions. Pour Bastille, le point-virgule
    # sépare les colonnes et latin-1 permet de retrouver « Crédits ». Les CSV sont lus
    # en texte et keep_default_na=False conserve les cartes vides sous la forme "".
    bas = pd.read_csv(os.path.join(D, "parties_bastille.csv"), sep=";", encoding="latin-1", dtype=str, keep_default_na=False)
    # Assembler la date et l’heure locales. Le format explicite fixe l’ordre jour/mois.
    # Le format AAAA-MM-JJ HH:MM:SS permet ensuite de comparer et trier les dates.
    bas = pd.DataFrame({"source": "bastille",
                        "horodatage": pd.to_datetime(bas["Date"] + " " + bas["Heure"], format="%d/%m/%Y %H:%M:%S").dt.strftime("%Y-%m-%d %H:%M:%S"),
                        "borne_id": bas["Borne"], "carte": bas["Carte"], "credits": bas["Crédits"], "score": bas["Score"]})
    # Pigalle fournit déjà un horodatage au format commun. Ramener carte_fidelite
    # à carte et laisser le traitement commun convertir les crédits tels que "8.0".
    pig = pd.read_csv(os.path.join(D, "parties_pigalle.csv"), dtype=str, keep_default_na=False)
    pig = pd.DataFrame({"source": "pigalle", "horodatage": pig["horodatage"], "borne_id": pig["borne_id"],
                        "carte": pig["carte_fidelite"], "credits": pig["credits"], "score": pig["score"]})
    # Batignolles livre un objet JSON par ligne. Convertir les secondes Unix en heure
    # de Paris avant d’écrire la date. En novembre, 23 h 15 UTC vaut 00 h 15 le lendemain.
    bat = pd.read_json(os.path.join(D, "parties_batignolles.jsonl"), lines=True, dtype=False)
    paris = ZoneInfo("Europe/Paris")
    # JSON null et la carte vide des CSV représentent tous deux une partie anonyme.
    bat = pd.DataFrame({"source": "batignolles",
                        "horodatage": [datetime.fromtimestamp(int(t), paris).strftime("%Y-%m-%d %H:%M:%S") for t in bat["ts"]],
                        "borne_id": bat["machine"], "carte": bat["card"].fillna(""), "credits": bat["coins"].astype(str), "score": bat["pts"].astype(str)})
    # Empiler les lignes une fois les noms harmonisés. La colonne source survit
    # à la concaténation. L’index pandas est recréé indépendamment pour ce lot.
    return pd.concat([bas, pig, bat], ignore_index=True)

def transformer(df):
    # 2. Normaliser avant de dédoublonner. " pig-02 " et "PIG-02" désignent la même
    # borne. On applique aussi cette convention aux cartes et on garde "" pour l’anonymat.
    df = df.copy()
    df["borne_id"] = df["borne_id"].str.strip().str.upper()
    df["carte"] = df["carte"].fillna("").str.strip().str.upper()
    # Convertir "8.0" et "8" à la même valeur. errors="coerce" transforme une valeur
    # illisible en valeur manquante. Pour les crédits, le contrôle d’intervalle la rejettera.
    # Int64 permet de représenter les scores entiers avec une valeur manquante.
    df["credits"] = pd.to_numeric(df["credits"], errors="coerce")
    df["score"] = pd.to_numeric(df["score"], errors="coerce").astype("Int64")
    # L’inventaire J1 détermine quelles bornes existent. Dans le lab, la déduplication
    # repose sur cinq champs normalisés. keep="first" marque les répétitions suivantes.
    connues = set(pd.read_csv(os.path.join(R, "borne.csv"), dtype=str)["borne_id"])
    cle = ["horodatage", "borne_id", "carte", "credits", "score"]
    # L’ordre fixe une priorité. Une borne inconnue avec 0 crédit reçoit le motif
    # borne_inconnue. between inclut les bornes 1 et 20. Le seuil de date s’applique
    # aux horodatages locaux déjà au même format.
    regles = [(~df["borne_id"].isin(connues), "borne_inconnue"),
              (~df["credits"].between(1, 20), "credits_invalides"),
              (df["carte"].str.startswith("TEST"), "carte_test"),
              (df["horodatage"] < "2026-11-02", "hors_periode"),
              (df.duplicated(subset=cle, keep="first"), "doublon")]
    # np.select retient le premier test vrai. Une ligne reçoit au plus un motif.
    # Le motif vide indique une ligne acceptée. Ainsi, lues = chargées + rejetées.
    df["motif"] = np.select([r[0] for r in regles], [r[1] for r in regles], default="")
    df["credits"] = df["credits"].astype("Int64")
    return df[df["motif"] == ""].drop(columns="motif"), df[df["motif"] != ""]

def charger(propres, rejets, lues):
    # 3. Écrire la sortie propre au format attendu par le labo. Le tri facilite la
    # comparaison avec la référence. Le CSV propre contient les cinq champs de la partie.
    # Le CSV de quarantaine conserve aussi la source et le premier motif pour l’audit.
    os.makedirs(R, exist_ok=True)
    propres.sort_values(["horodatage", "borne_id"])[["horodatage", "borne_id", "carte", "credits", "score"]].to_csv(os.path.join(R, "parties_nettoyees.csv"), index=False)
    rejets.to_csv(os.path.join(R, "rejets.csv"), index=False)
    # Le taux de rejet prend toutes les lignes brutes au dénominateur. value_counts()
    # compte les rejets par motif et leur somme doit retrouver le total rejeté.
    qualite = {"lignes_lues": lues, "lignes_chargees": len(propres), "lignes_rejetees": len(rejets),
               "rejets_par_motif": rejets["motif"].value_counts().to_dict(),
               "taux_rejet_pct": round(100 * len(rejets) / lues, 1),
               # Expert. Comparer à "" donne un booléen par ligne chargée. La moyenne
               # compte les cartes renseignées et divise par toutes les parties chargées.
               "completude_carte_pct": round(100 * (propres["carte"] != "").mean(), 1),
               # Expert. Compter les lues avant filtrage revient ici à recombiner
               # propres et rejets, qui couvrent exactement le lot. Pour chaque source,
               # les sommes des masques donnent ses lignes chargées et rejetées.
               "par_source": {s: {"lues": int(n), "chargees": int((propres["source"] == s).sum()), "rejetees": int((rejets["source"] == s).sum())}
                              for s, n in pd.concat([propres, rejets])["source"].value_counts().items()}}
    json.dump(qualite, open(os.path.join(R, "j3_qualite.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return qualite

if __name__ == "__main__":
    # Capturer le nombre lu à l’extraction. À la fin, le JSON permet de vérifier
    # la conservation des effectifs au total et séparément pour chaque bar.
    brut = extraire()
    propres, rejets = transformer(brut)
    print(charger(propres, rejets, len(brut)))
