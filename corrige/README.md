# J4 · ELT, rejeu et historique

[Ouvrir le corrigé expliqué](corrige-j4.pdf) · [Schéma à projeter](schema-j4.png) · [Schéma vectoriel](schema-j4.svg) · [Source Mermaid](schema-j4.mmd).

Travaille dans une copie du labo étudiant. Place le dossier `corrige/` à côté de `lab.py`, puis ouvre un terminal dans le dossier qui contient `lab.py`. Rejoue J1 puis J2. Pour observer le premier chargement, pars d’un `rendus/entrepot.db` qui vient de J2.

```text
uv run --locked python corrige/j4_elt.py
uv run --locked python corrige/j4_elt.py
cp corrige/j4_etl_ou_elt.md rendus/
uv run --locked python lab.py verifier j4
```

Le vérificateur écrit `resultat-j4.txt`. Le premier passage ajoute 78 faits et le second zéro. La cible compte 3 962 faits après chacun de ces deux passages. Garde l’entrepôt pour J5.
