"""Corrigé J3 : l'ETL des trois bars (extraire, transformer, contrôler, charger)."""
import json, os
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

BASE = os.environ.get("LAB", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D, R = os.path.join(BASE, "donnees"), os.path.join(BASE, "rendus")
COLS = ["source", "horodatage", "borne_id", "carte", "credits", "score"]

def extraire():
    bas = pd.read_csv(os.path.join(D, "parties_bastille.csv"), sep=";", encoding="latin-1", dtype=str, keep_default_na=False)
    bas = pd.DataFrame({"source": "bastille",
                        "horodatage": pd.to_datetime(bas["Date"] + " " + bas["Heure"], format="%d/%m/%Y %H:%M:%S").dt.strftime("%Y-%m-%d %H:%M:%S"),
                        "borne_id": bas["Borne"], "carte": bas["Carte"], "credits": bas["Crédits"], "score": bas["Score"]})
    pig = pd.read_csv(os.path.join(D, "parties_pigalle.csv"), dtype=str, keep_default_na=False)
    pig = pd.DataFrame({"source": "pigalle", "horodatage": pig["horodatage"], "borne_id": pig["borne_id"],
                        "carte": pig["carte_fidelite"], "credits": pig["credits"], "score": pig["score"]})
    bat = pd.read_json(os.path.join(D, "parties_batignolles.jsonl"), lines=True, dtype=False)
    paris = ZoneInfo("Europe/Paris")
    bat = pd.DataFrame({"source": "batignolles",
                        "horodatage": [datetime.fromtimestamp(int(t), paris).strftime("%Y-%m-%d %H:%M:%S") for t in bat["ts"]],
                        "borne_id": bat["machine"], "carte": bat["card"].fillna(""), "credits": bat["coins"].astype(str), "score": bat["pts"].astype(str)})
    return pd.concat([bas, pig, bat], ignore_index=True)

def transformer(df):
    df = df.copy()
    df["borne_id"] = df["borne_id"].str.strip().str.upper()
    df["carte"] = df["carte"].fillna("").str.strip().str.upper()
    df["credits"] = pd.to_numeric(df["credits"], errors="coerce")
    df["score"] = pd.to_numeric(df["score"], errors="coerce").astype("Int64")
    connues = set(pd.read_csv(os.path.join(R, "borne.csv"), dtype=str)["borne_id"])
    cle = ["horodatage", "borne_id", "carte", "credits", "score"]
    regles = [(~df["borne_id"].isin(connues), "borne_inconnue"),
              (~df["credits"].between(1, 20), "credits_invalides"),
              (df["carte"].str.startswith("TEST"), "carte_test"),
              (df["horodatage"] < "2026-11-02", "hors_periode"),
              (df.duplicated(subset=cle, keep="first"), "doublon")]
    df["motif"] = np.select([r[0] for r in regles], [r[1] for r in regles], default="")
    df["credits"] = df["credits"].astype("Int64")
    return df[df["motif"] == ""].drop(columns="motif"), df[df["motif"] != ""]

def charger(propres, rejets, lues):
    os.makedirs(R, exist_ok=True)
    propres.sort_values(["horodatage", "borne_id"])[["horodatage", "borne_id", "carte", "credits", "score"]].to_csv(os.path.join(R, "parties_nettoyees.csv"), index=False)
    rejets.to_csv(os.path.join(R, "rejets.csv"), index=False)
    qualite = {"lignes_lues": lues, "lignes_chargees": len(propres), "lignes_rejetees": len(rejets),
               "rejets_par_motif": rejets["motif"].value_counts().to_dict(),
               "taux_rejet_pct": round(100 * len(rejets) / lues, 1),
               "completude_carte_pct": round(100 * (propres["carte"] != "").mean(), 1),
               "par_source": {s: {"lues": int(n), "chargees": int((propres["source"] == s).sum()), "rejetees": int((rejets["source"] == s).sum())}
                              for s, n in pd.concat([propres, rejets])["source"].value_counts().items()}}
    json.dump(qualite, open(os.path.join(R, "j3_qualite.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return qualite

if __name__ == "__main__":
    brut = extraire()
    propres, rejets = transformer(brut)
    print(charger(propres, rejets, len(brut)))
