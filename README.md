# PIXEL BAR · Modélisation data et pipelines ETL / ELT

Cybersup · M1 DATA/IA · Bloc 02

Du lundi 7 au vendredi 11 décembre 2026

Tu rejoins l’équipe data de Samia, qui gère trois bars d’arcade. Chaque matin, elle pose une question sur ses données. Tu construis les preuves qui lui permettront de décider jusqu’au projet Happy Hour du vendredi.

## Ressources du cours

| Document | Usage |
| --- | --- |
| [Slides du cours](supports/pixel-bar-slides.pptx) | Notions, exemples, démonstrations et consignes de TP |
| [Support étudiant](supports/pixel-bar-support-etudiant.pdf) | Lecture autonome, commandes, preuves attendues et auto-tests |
| [Mission J1 · Audit de l’inventaire](supports/mission-j1.md) | Enquête, trois preuves de TP, contre-expertise facultative et restitution |
| [Mission J2 · Parties et crédits](supports/mission-j2.md) | Deux classements à comparer et des jointures à contrôler |
| [Mission J3 · Qualité des imports](supports/mission-j3.md) | Trois formats, une décision de publication et un cas limite autour de minuit |
| [Mission J4 · Rejeu](supports/mission-j4.md) | Vérifier une relance après incident et tester un lot en partie connu |
| [Mission J5 · Décision Happy Hour](supports/mission-j5.md) | Comparer les ventes et les jeux, tester le ratio et défendre un pilote |
| [Ressources théoriques et techniques](supports/ressources-theorie.md) | Lexique des slides, exemples commentés et questions de préparation avant le TP |
| [Illustrations Pele](supports/illustrations-pele/README.md) | Schémas SVG et sources Mermaid à ouvrir dans le Playground |
| [Guide étudiant](supports/pixel-bar-guide-etudiant.pdf) | Installation, cahier des TP et niveaux experts |
| [Syllabus](supports/pixel-bar-syllabus.pdf) | Objectifs, déroulé et évaluation |
| [Télécharger le labo](lab/pixel-bar-lab.zip?raw=1) | Scripts à compléter, données et vérificateur |

## Corrigés par jour

Le corrigé de chaque jour sera publié dans sa branche dédiée après la séance. Pendant le TP, utilise le guide, la fiche de mission et le vérificateur du labo pour préparer ton rendu.

## Planning du 7 au 11 décembre

**Pause déjeuner de 12 h à 13 h chaque jour.** Les séances commencent à 9 h et l’après-midi reprend à 13 h. Ce planning actualise les horaires indiqués dans le kit d’origine.

| Jour | De 9 h à 12 h | Après la pause |
| --- | --- | --- |
| Lundi 7 | Enquête sur le quatrième couple nom–adresse, installation, normalisation et SQL. Atelier guidé 1.1 de 11 h 30 à 12 h. | TP 1.2–1.4 à 13 h, trois preuves et défi facultatif. Restitution et vérification à 16 h 30, dépôt à 17 h. |
| Mardi 8 | Parties ou crédits ? Grain, étoile et jointures. Atelier 2.1 de 11 h 30 à 12 h. | TP 2.2–2.4 à 13 h, défi facultatif dès que les preuves sont prêtes. Restitution et vérification à 16 h 30, dépôt avant 17 h. |
| Mercredi 9 | Peut-on publier ? Formats, fuseaux et rejets. Atelier 3.1 de 11 h 30 à 12 h. | TP 3.2–3.4 à 13 h, défi facultatif sur un lot fictif. Restitution et vérification à 16 h 30, dépôt avant 17 h. |
| Jeudi 10 | Peut-on relancer ? ELT, transactions et historique. Atelier guidé à 10 h 45. | TP à 13 h, puis à 15 h. Défi facultatif en base de test. Créneaux de l’école de 14 h à 15 h et à partir de 16 h. Dépôt avant 15 h 55. |
| Vendredi 11 | Quel bar pour le pilote ? QCM à 9 h, pannes à 9 h 50, théorie à 10 h 45 et projet guidé à 11 h 15. | Projet à 13 h et défi facultatif sur la période du ratio. Dépôt avant 14 h 45, soutenances à 15 h, clôture à 16 h 15. |

## Installer le labo le lundi matin

Le labo utilise **uv**, qui installe Python 3.14 et crée un environnement `.venv` avec les versions prévues pour le cours. L’installation se fait une fois pour les cinq jours. SQLite est fourni avec Python.

### 1. Installer uv

Exécute la commande de ton système si `uv --version` ne fonctionne pas encore.

**macOS ou Linux** (Terminal, Bash ou Zsh)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Sous macOS, si Homebrew est déjà installé, tu peux aussi utiliser `brew install uv`.

**Windows** (PowerShell)

```powershell
winget install --id astral-sh.uv --exact
```

Si WinGet est indisponible, la documentation d’Astral indique l’installateur autonome et les binaires Windows. Après l’installation, ferme et rouvre le terminal, puis vérifie avec `uv --version`. [Installer uv selon ton système](https://docs.astral.sh/uv/getting-started/installation/)

### 2. Télécharger le labo et ouvrir le bon dossier

1. Connecte-toi au compte GitHub invité, puis [télécharge le labo étudiant](lab/pixel-bar-lab.zip?raw=1). Le lien permet de travailler sans Git. Si tu as déjà cloné le dépôt, l’archive est dans `lab/`. Si ton invitation GitHub est en attente, demande l’archive au formateur.
2. Décompresse l’archive dans un dossier où tu peux écrire, par exemple dans Documents. Ouvre le dossier `pixel-bar-lab/` dans ton éditeur. Un éditeur de texte suffit pour les TP. [Télécharger VS Code si besoin](https://code.visualstudio.com/Download)
3. Ouvre un terminal dans ce dossier. Lance `ls` sur macOS ou Linux ou `Get-ChildItem` dans PowerShell. Tu dois voir au même niveau `lab.py`, `pyproject.toml`, `uv.lock`, `donnees/` et `travail/`. Le fichier `.python-version` peut être masqué par ton système.

Si tu as déjà commencé avec une version antérieure de l’archive, récupère seulement `pyproject.toml`, `uv.lock` et `.python-version` depuis la nouvelle archive. Place-les à côté de ton `lab.py` pour poursuivre dans ton dossier habituel.

### 3. Installer Python et les dépendances

Ces commandes sont communes à macOS, Linux et Windows. Lance-les depuis le dossier qui contient `lab.py`.

```text
uv python install 3.14
uv sync --locked
uv run --locked python --version
uv run --locked python -c "import pandas, numpy, sqlite3; from zoneinfo import ZoneInfo; print('pandas', pandas.__version__, '| NumPy', numpy.__version__, '| SQLite', sqlite3.sqlite_version, '| Fuseau', ZoneInfo('Europe/Paris'))"
uv run --locked python lab.py etat
```

`uv sync --locked` crée `.venv` et utilise le fichier de verrou pour installer les versions prévues. Le paquet `tzdata` fournit les fuseaux nécessaires au TP du mercredi, notamment sous Windows. Ensuite, `uv run --locked python` suffit pour lancer chaque commande du labo. [Python avec uv](https://docs.astral.sh/uv/guides/install-python/) · [Fichier de verrou uv](https://docs.astral.sh/uv/concepts/projects/sync/) · [Données de fuseau horaire](https://docs.python.org/3/library/zoneinfo.html#data-sources)

Si tu utilises VS Code avec son extension Python, ouvre la palette de commandes et choisis **Python: Select Interpreter**. Sélectionne `.venv/bin/python` sur macOS ou Linux ou `.venv\Scripts\python.exe` sous Windows. Le même environnement sert dans le terminal et dans l’éditeur.

### 4. Régler le nom d’équipe et valider l’installation

**macOS ou Linux**

```bash
export EQUIPE=prenom1-prenom2
uv run --locked python lab.py verifier j1
```

**Windows (PowerShell)**

```powershell
$env:EQUIPE = "prenom1-prenom2"
uv run --locked python lab.py verifier j1
```

Remplace `prenom1-prenom2` par les prénoms de ton équipe. Tu es prêt quand la commande de test affiche les versions de pandas, NumPy et SQLite et le fuseau `Europe/Paris`, que `etat` liste `donnees/`, `travail/` et `rendus/`, et que `resultat-j1.txt` porte le bon nom d’équipe. **0/20 avant le TP est normal.**

### En cas de blocage

| Tu vois… | Essaie ceci |
| --- | --- |
| `uv` introuvable | Ferme et rouvre le terminal après l’installation, puis relance `uv --version`. Ouvre à nouveau l’éditeur si tu utilises son terminal. Si l’installeur affiche une commande pour mettre à jour le `PATH`, applique-la dans le terminal. |
| `lab.py` ou `pyproject.toml` introuvable | Entre dans le dossier décompressé de niveau le plus profond. Si tu vois `lab.py` sans `pyproject.toml` ni `uv.lock`, prends l’archive de ce dépôt ou récupère les trois fichiers d’installation comme indiqué à l’étape 2. |
| `ModuleNotFoundError` ou `ZoneInfoNotFoundError` | Depuis `pixel-bar-lab/`, relance `uv sync --locked` et utilise `uv run --locked python` pour la commande qui échouait. Dans l’éditeur, vérifie aussi l’interpréteur sélectionné. |
| Erreur de certificat sur le réseau de l’école | Si le certificat du réseau est déjà installé sur ton poste, essaie `uv --system-certs python install 3.14` puis `uv --system-certs sync --locked`. Montre le message exact au formateur si l’erreur persiste. |
| Téléchargement indisponible | Si ton environnement a déjà été synchronisé, tu peux travailler avec `uv run --offline --locked python lab.py etat`. Pour une première installation, montre la commande et le message au formateur et rejoins provisoirement un poste équipé. |

À chaque nouveau terminal, reviens dans `pixel-bar-lab/` et renseigne à nouveau `EQUIPE` avant la vérification. Garde le même dossier de labo toute la semaine pour retrouver tes résultats.

## Travailler dans le labo

Complète les zones `À TOI` dans le script du jour sous `travail/`. Le vérificateur lit tes productions dans `rendus/` et crée `resultat-jN.txt` à la racine du labo. Le premier résultat à 0/20 avant le TP est normal.

Repères à lancer depuis `pixel-bar-lab/`. Remplace `j1` par le jour concerné.

```text
uv run --locked python travail/j1_normaliser.py
uv run --locked python lab.py verifier j1
uv run --locked python lab.py sql "SELECT COUNT(*) FROM borne" --base pixel.db
uv run --locked python lab.py panne 1
```

La commande SQL suppose que `rendus/pixel.db` existe. `panne` sert à la salle des pannes du vendredi. Pour rejouer une démonstration depuis le dossier des supports, remplace le chemin d’exemple par celui de ton dossier décompressé.

```text
uv run --project "chemin/vers/pixel-bar-lab" --locked python demos-theorie.py j1-audit
```

| Jour | Niveau | Échéance EdSquare |
| --- | --- | --- |
| Lundi 7 | J1 · Modèle relationnel et normalisation | 17 h |
| Mardi 8 | J2 · Entrepôt en étoile | 17 h |
| Mercredi 9 | J3 · ETL et qualité des données | 17 h |
| Jeudi 10 | J4 · ELT, rejeu et historique | 15 h 55 |
| Vendredi 11 | J5 · Diagnostic et projet Happy Hour | 14 h 45 pour le projet |

Les remises se font sur EdSquare. Pour le détail des fichiers attendus, ouvre le support étudiant et le guide du kit.
