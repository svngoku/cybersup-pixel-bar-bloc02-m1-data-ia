# Illustrations Pele du cours PIXEL BAR

Cinq schémas accompagnent les notions et les démos des cinq jours. Les images SVG sont prêtes à projeter. Pour modifier un schéma, ouvre son fichier Mermaid, copie le texte et colle-le dans le Playground. [Playground Pele](https://pele.run/playground)

## J1 · Modèle relationnel

Repère de quel côté d’une relation se trouve la clé étrangère. Une partie peut être enregistrée même si le joueur n’est pas identifié. [Source Mermaid](01-modele-relationnel.mmd) · [Exemples entité–relation](https://pele.run/examples/er)

![Modèle relationnel PIXEL BAR avec liens entre bar, borne, jeu, partie et joueur](01-modele-relationnel.svg)

## J2 · Entrepôt en étoile

Pars du grain « une ligne par partie ». Suis la clé qui permet d’analyser les crédits par bar, par date ou par joueur. [Source Mermaid](02-etoile.mmd) · [Exemples de flux](https://pele.run/examples/flowchart)

![Table de faits des parties liée aux dimensions date, borne et joueur](02-etoile.svg)

## J3 · Préparation des exports

Suis l’un des trois exports jusqu’au contrat commun. Identifie où le type des crédits et le fuseau horaire doivent être harmonisés. [Source Mermaid](03-etl.mmd) · [Exemples de flux](https://pele.run/examples/flowchart)

![Flux des trois exports de parties vers la préparation des données](03-etl.svg)

## J4 · Rejeu d’un lot

Lis la séquence de haut en bas. Compare le nombre de faits insérés avec le nombre de traces ajoutées au journal lors du deuxième passage. [Source Mermaid](04-rejeu.mmd) · [Exemples de séquence](https://pele.run/examples/sequence)

![Deux exécutions du même lot et résultat de chaque passage](04-rejeu.svg)

## J5 · Constellation des parties et des ventes

Suis les deux chemins vers le bar et repère la dimension date commune. Avant de calculer le ratio, établis une seule ligne par bar et par périmètre de dates dans chaque agrégat. [Source Mermaid](05-constellation.mmd) · [Exemples de flux](https://pele.run/examples/flowchart)

![Deux tables de faits avec leur calendrier partagé et les chemins vers le bar](05-constellation.svg)
