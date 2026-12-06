# Exemple de note · ETL ou ELT chez PIXEL BAR

Mercredi, notre ETL lit les trois exports et transforme les données en Python avant d’écrire le fichier propre. Cette organisation nous permet d’aligner les formats, de convertir les horodatages et de conserver les rejets avec leur motif.

Jeudi, le flux suit un ELT. Le script charge le lot brut en texte dans la table de staging `stg_parties`, puis SQLite calcule les dates, rattache les dimensions et insère les faits retenus. Le staging permet de revenir aux valeurs reçues et de remplacer le seul lot rejoué.

`DISTINCT` retire les répétitions identiques du lot et `NOT EXISTS` vérifie la clé dans les faits déjà présents. Pour le lot du TP, l’état de la table des faits reste stable au rejeu. Cette propriété est l’idempotence du chargement. Nous le vérifions en comparant les clés et les mesures après les deux passages. Le journal conserve le nom du lot, les heures, les lignes lues et insérées et le statut des passages parvenus à l’écriture `ok`.

Dans le script du kit, la validation du staging précède les requêtes de transformation et le journal s’écrit après l’insertion des faits. Les faits peuvent donc être présents avant l’écriture du journal. Après un arrêt, nous contrôlons la table des faits et le journal séparément avant de relancer.
