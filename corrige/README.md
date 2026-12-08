# J3 · ETL et contrôle qualité

[Ouvrir le corrigé expliqué](corrige-j3.pdf) · [Schéma à projeter](schema-j3.png) · [Schéma vectoriel](schema-j3.svg) · [Source Mermaid](schema-j3.mmd).

Travaille dans une copie du labo étudiant. Place le dossier `corrige/` à côté de `lab.py`, puis ouvre un terminal dans le dossier qui contient `lab.py`. Rejoue J1 pour obtenir `rendus/borne.csv`, que J3 utilise pour identifier les bornes connues.

```text
uv run --locked python corrige/j3_etl.py
uv run --locked python lab.py verifier j3
```

Le vérificateur écrit `resultat-j3.txt`. Tu dois retrouver 3 980 lignes lues, 3 884 chargées et 96 rejetées dans le bilan J3.
