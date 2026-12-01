# Magic Stove – Brahma (Bestove)

Intégration Home Assistant pour les poêles à granulés équipés de la carte
**Brahma BTouchPellet** (ex. Bestove Bravo), via le cloud FTP Brahma.

## Entités

| Entité | Type | Description |
|---|---|---|
| Température ambiante | capteur | °C |
| Consigne | capteur | consigne lue sur le poêle (°C) |
| Débit pellet | capteur | niveau de puissance |
| État | capteur | Arrêt, Prêt, Allumage, Combustion, Refroidissement… |
| Défaut | capteur | code défaut (0 = aucun) |
| Code état | capteur (diagnostic) | code brut de l'état |
| En marche | capteur binaire | vrai dès que le poêle n'est ni à l'arrêt ni prêt |
| Défaut actif | capteur binaire | vrai si un code défaut est présent |
| Commande en attente | capteur binaire (diagnostic) | vrai tant que le poêle n'a pas pris en compte la dernière commande |
| Consigne cible | nombre (5–35 °C) | envoie une nouvelle consigne au poêle |

> Marche/arrêt : pas encore disponible. La commande d'allumage/extinction du
> BTouchPellet n'est pas encore identifiée ; elle sera ajoutée dès qu'elle
> aura été relevée sur l'application officielle.

## Installation

### HACS (dépôt personnalisé)
1. HACS → ⋮ → *Dépôts personnalisés* → URL de ce dépôt, catégorie *Intégration*.
2. Installer **Magic Stove – Brahma**, puis redémarrer Home Assistant.

### Manuelle
Copier `custom_components/magic_stove` dans le dossier `custom_components`
de la configuration Home Assistant, puis redémarrer.

## Configuration

1. Créer `magic_stove_ftp.json` à la racine de la configuration Home Assistant
   (à côté de `configuration.yaml`) sur le modèle de
   [`magic_stove_ftp.example.json`](magic_stove_ftp.example.json). La clé est
   l'identifiant du poêle (adresse MAC en minuscules, sans séparateurs).
2. Paramètres → Appareils et services → Ajouter → **Magic Stove – Brahma**.
3. Saisir le nom, l'identifiant du poêle et l'intervalle (30–3600 s, 60 par défaut).

⚠️ Ne publiez jamais `magic_stove_ftp.json` : il est exclu par `.gitignore`.

## Fonctionnement

- Lecture : `realtime.txt` et `config.txt` dans
  `WebServer/BTouchPellet/0001/<ID>/` sur `ftp16.cloud.brahma.it`.
- Commande : réécriture de `config.txt` avec la MAC du poêle dans le champ 0
  (marqueur « commande en attente ») ; le poêle l'applique en général en
  une minute environ, puis remet le marqueur à zéro.

## Tests

```bash
pip install pytest
pytest tests
```
