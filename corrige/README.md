# J5 · Projet Happy Hour

[Ouvrir le corrigé expliqué](corrige-j5.pdf) · [Schéma à projeter](schema-j5.png) · [Schéma vectoriel](schema-j5.svg) · [Source Mermaid](schema-j5.mmd).

[QCM corrigé, avec les 30 explications](qcm-corrige.pdf) · [Exemple de rapport individuel](j5_dossier.md) · [Exemple de rapport des pannes](j5_pannes.md).

Travaille dans une copie du labo étudiant. Place le dossier `corrige/` à côté de `lab.py`, puis ouvre un terminal dans le dossier qui contient `lab.py`. Rejoue J1, J2 puis J4 dans la même copie de labo. Garde l’entrepôt de J4 pour construire les ventes et calculer la recommandation.

```text
uv run --locked python corrige/j5_projet.py
cp corrige/j5_dossier.md rendus/
uv run --locked python lab.py verifier j5
```

Le vérificateur écrit `resultat-j5.txt`. Le chiffre d’affaires boissons est de 66 381 € sur le fichier complet. Le PDF explique le calcul du ratio par bar et le diagnostic des copies de panne.
