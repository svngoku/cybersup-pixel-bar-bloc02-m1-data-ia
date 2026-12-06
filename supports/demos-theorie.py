"""Rejoue les exemples des slides sans modifier les fichiers du lab."""

import argparse
from contextlib import closing
import sqlite3


def exemple_sql(preparation, requete):
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as base:
        base.executescript(preparation)
        return base.execute(requete).fetchall()


def j1():
    """Conserver les zéros à gauche et vérifier l’unicité d’un identifiant."""
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as base:
        base.executescript("""
            CREATE TABLE borne_ex (
                code TEXT PRIMARY KEY NOT NULL,
                bar TEXT NOT NULL
            );
            INSERT INTO borne_ex VALUES ('01', 'Nord'), ('1', 'Sud');
        """)
        print("Codes conservés", base.execute("SELECT code, bar FROM borne_ex ORDER BY code").fetchall())
        print("Nombre de bornes", base.execute("SELECT COUNT(*) FROM borne_ex").fetchone()[0])
        try:
            base.execute("INSERT INTO borne_ex VALUES ('01', 'Est')")
        except sqlite3.IntegrityError:
            print("Le doublon 01 est refusé par la clé primaire.")


def j1_audit():
    """Repérer une borne sans bar, puis compter les bornes par bar."""
    with closing(sqlite3.connect(":memory:")) as base:
        base.executescript("""
            CREATE TABLE bar (id TEXT PRIMARY KEY NOT NULL, nom TEXT NOT NULL);
            CREATE TABLE inventaire (id TEXT PRIMARY KEY NOT NULL, bar_id TEXT);
            INSERT INTO bar VALUES ('B1', 'Nord'), ('B2', 'Sud'), ('B3', 'Est');
            INSERT INTO inventaire VALUES
                ('N1', 'B1'), ('N2', 'B1'), ('S1', 'B2'), ('X1', 'B9');
        """)
        orphelines = base.execute("""
            SELECT i.id, i.bar_id
            FROM inventaire i LEFT JOIN bar b ON b.id = i.bar_id
            WHERE b.id IS NULL;
        """).fetchall()
        effectifs = base.execute("""
            SELECT b.nom, COUNT(i.id) AS nb, COUNT(*) AS lignes_jointes
            FROM bar b LEFT JOIN inventaire i ON i.bar_id = b.id
            GROUP BY b.id, b.nom
            ORDER BY nb DESC, b.nom;
        """).fetchall()

    print("Bornes sans bar (borne, référence lue)", orphelines)
    print("Par bar (nom, nombre de bornes, nombre de lignes jointes)", effectifs)


def j2():
    """Joindre les bornes, filtrer le jour, puis compter et sommer par bar."""
    lignes = exemple_sql(
        """
        CREATE TABLE borne_ex (id TEXT PRIMARY KEY, nom TEXT NOT NULL);
        CREATE TABLE partie_ex (
            borne_id TEXT, jour TEXT, credits INTEGER
        );
        INSERT INTO borne_ex VALUES ('A1', 'Nord');
        INSERT INTO partie_ex VALUES
            ('A1', '2026-10-10', 2),
            ('A1', '2026-10-10', 3),
            ('A1', '2026-10-11', 7);
        """,
        """
        SELECT b.nom, COUNT(*) AS nb, SUM(p.credits) AS total
        FROM partie_ex AS p
        JOIN borne_ex AS b ON p.borne_id = b.id
        WHERE p.jour = '2026-10-10'
        GROUP BY b.nom;
        """,
    )
    print("Bar, nombre de parties, crédits", lignes)


def j3():
    """Distinguer ce que contenait le fichier et ce que donne la conversion."""
    import pandas as pd

    brut = pd.Series(["2.0", "", "abc"])
    nombres = pd.to_numeric(brut, errors="coerce")
    for entree, nombre in zip(brut, nombres):
        resultat = "valeur absente" if pd.isna(nombre) else float(nombre)
        print(f"{entree!r} devient {resultat}")
    instant = pd.Timestamp("2026-11-18 23:15", tz="UTC")
    print("Instant UTC", instant.isoformat())
    print("Instant à Paris", instant.tz_convert("Europe/Paris").isoformat())


def j4():
    """Annuler une insertion et vérifier la ligne déjà présente."""
    lignes = exemple_sql(
        """
        CREATE TABLE t (id INTEGER PRIMARY KEY);
        INSERT INTO t VALUES (1);
        BEGIN;
        INSERT INTO t VALUES (2);
        ROLLBACK;
        """,
        "SELECT COUNT(*) FROM t;",
    )
    print("Nombre de lignes après ROLLBACK", lignes[0][0])


def j5():
    """Calculer une somme par bar de chaque côté avant de diviser."""
    lignes = exemple_sql(
        """
        CREATE TABLE jeu_ex (bar TEXT, credits INTEGER);
        CREATE TABLE vente_ex (bar TEXT, montant INTEGER);
        INSERT INTO jeu_ex VALUES ('Nord', 2), ('Nord', 3), ('Ouest', 0);
        INSERT INTO vente_ex VALUES
            ('Nord', 4), ('Nord', 5), ('Nord', 6), ('Ouest', 3);
        """,
        """
        WITH j AS (
            SELECT bar, SUM(credits) AS ca FROM jeu_ex GROUP BY bar
        ), v AS (
            SELECT bar, SUM(montant) AS ca FROM vente_ex GROUP BY bar
        )
        SELECT j.bar, 1.0 * v.ca / NULLIF(j.ca, 0)
        FROM j JOIN v USING (bar) ORDER BY j.bar;
        """,
    )
    for bar, ratio in lignes:
        print(f"{bar} : {ratio if ratio is not None else 'ratio indéfini'}")


DEMOS = {"j1": j1, "j1-audit": j1_audit, "j2": j2, "j3": j3, "j4": j4, "j5": j5}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jour", nargs="?", choices=["tous", *DEMOS], default="tous")
    arguments = parser.parse_args()
    jours = DEMOS if arguments.jour == "tous" else [arguments.jour]
    for jour in jours:
        print(f"\n{jour.upper()}")
        DEMOS[jour]()


if __name__ == "__main__":
    main()
