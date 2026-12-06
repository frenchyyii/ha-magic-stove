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
| Mode actuel | capteur | Auto ou Manuel, lu sur le poêle |
| Défaut | capteur | code défaut (0 = aucun) ; attributs : code du livret, titre, description, solutions, fiche, lien |
| Défaut explication | capteur | « ERR 04 · Perte de flamme… » ou « Aucun défaut », mêmes attributs |
| Code état | capteur (diagnostic) | code brut de l'état |
| En marche | capteur binaire | vrai dès que le poêle n'est ni à l'arrêt ni prêt |
| Allumé | capteur binaire | drapeau marche/arrêt du poêle (`realtime.txt` champ 8) |
| Défaut actif | capteur binaire | vrai si un code défaut est présent |
| Commande en attente | capteur binaire (diagnostic) | vrai tant que le poêle n'a pas pris en compte la dernière commande |
| Consigne cible | nombre (5–35 °C) | envoie une nouvelle consigne au poêle |
| Débit cible | menu déroulant (1–5) | envoie un nouveau niveau de débit pellet |
| Mode | menu déroulant (Auto / Manuel) | change le mode de fonctionnement |
| Allumer | bouton | demande l'allumage (`config.txt` champ 6 = 1) |
| Éteindre | bouton | demande l'extinction (`config.txt` champ 6 = 0) |

## ⚠️ Avertissements

- **Les commandes agissent sur le poêle réel.** Consigne, débit et mode
  réécrivent `config.txt` sur le cloud Brahma ; le poêle les applique en
  quelques secondes à une minute. Restez à proximité lors des premiers essais.
- **Débit : 1 minimum, 5 maximum.** Une valeur hors de cette plage est
  refusée, et rien n'est envoyé si le poêle est déjà au débit demandé (pas de
  hausse à 5, pas de baisse à 1). Les écritures de débit 1 et 2 ont été
  validées ; 3 à 5 n'ont pas encore été essayés depuis l'intégration.
- Passer en **Auto** peut déclencher un refroidissement si la température
  ambiante dépasse déjà la consigne : c'est le poêle qui décide.
- **Marche/arrêt (nouveau en 0.5.0).** Les boutons écrivent `config.txt`
  champ 6 (1 = allumer, 0 = éteindre). Rien n'est envoyé si le poêle est déjà
  dans l'état demandé (`realtime.txt` champ 8). **Extinction vérifiée une fois**
  (05/12, pendant un allumage : `realtime` champ 8 passé à 0 en ~1 min 30).
  **Allumage par FTP pas encore vérifié** : la valeur 1 est déduite.
  Confirmation dans `log.txt` : `01` = allumage, `2A` = extinction (vu avec la
  télécommande ; l'extinction par FTP n'a pas ajouté de ligne au journal).
- **Bloc de paramètres.** Quand il lit une commande, le poêle applique aussi
  le long bloc hexadécimal de fin de `config.txt`. Depuis 0.5.0, ce bloc est
  recopié depuis `realtime.txt` (champs 11 et 12) pour ne jamais renvoyer de
  paramètres périmés.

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
  quelques secondes à une minute, puis remet le marqueur à zéro.
- À chaque commande, débit, consigne, mode, marche/arrêt et bloc de paramètres sont **recopiés depuis
  `realtime.txt`** (état réel du poêle) et seule la valeur demandée change :
  `config.txt` peut contenir des valeurs périmées, car l'application et la
  télécommande ne l'écrivent pas.
- Une erreur FTP 550 juste après une écriture est normale (le poêle réécrit
  le fichier) : l'envoi est réessayé automatiquement (3 tentatives).

### Format des fichiers (champs séparés par `;`, indexés à partir de 0)

| Champ | `realtime.txt` | `config.txt` |
|---|---|---|
| 0 | — | MAC du poêle = commande en attente, `000000000000` sinon |
| 1 | heure (hex `HH:MM`) | heure de la commande (hex) |
| 2 | jour | jour de la semaine |
| 3 | débit (décimal 1–5) | débit demandé (décimal 1–5) |
| 4 | consigne (hex, °C) | consigne demandée (hex, °C) |
| 5 | température ambiante (hex, °C) | mode demandé (1 auto / 0 manuel) |
| 6 | état (hex : 05 combustion, 09 refroidissement…) | marche/arrêt demandé (1 / 0) |
| 7 | mode (1 auto / 0 manuel) | zéros (= realtime 11) |
| 8 | marche/arrêt (1 / 0) | bloc de paramètres (= realtime 12) |
| 9 | code défaut (hex) | — |

`log.txt` : `origine;heure;jour;valeur`, où `valeur` est la nouvelle valeur
(0x24/0x25/0x26 = débit 1/2/3, 0x15–0x18 ≈ consigne 21–24 °C, 03 = passage
en auto, 02 = retour en manuel, 01 = allumage et 2A = extinction (confirmés) ; 2E = enregistrement d'un défaut
(déduit, vu le 05/12 à 20 h 29 avec le défaut 04) ; 37 = déverrouillage /
acquittement de l'erreur (déduit, vu le 05/12 à 20 h 52)). L'origine `FFFFFFFFFFFF` correspond à
l'application ou à la télécommande, la MAC à une écriture de l'intégration.
Le journal et `realtime.txt` arrivent avec un peu de retard.

## Livret du poêle

**Dans Home Assistant (0.6.0)** : un onglet **Poêle – livret** apparaît dans la
barre latérale. Il présente toutes les erreurs (une fiche par erreur, avec
description et solutions), les icônes de l'écran, l'entretien annuel et les
schémas de branchement de la carte. Quand Home Assistant est ouvert, l'onglet
affiche l'état et le défaut en cours du poêle et met en avant la fiche
concernée.

En haut de l'onglet, le bouton **← Retour au poêle** (0.6.2) ramène à la page
d'où l'on vient. Un tableau de bord peut ouvrir l'onglet avec
`/poele-livret?retour=/chemin/de/la/vue` : le bouton ramène alors à cette vue.

Sur la carte de l'appareil (*Paramètres → Appareils et services → Magic
Stove → Bestove*), le bouton **Visiter** (0.6.1) ouvre directement cet onglet.

Quand le poêle signale un défaut, une alerte apparaît aussi dans
*Paramètres → Réparations* avec l'explication, les solutions et un lien vers
la fiche. Elle disparaît d'elle-même quand le défaut n'est plus signalé.
Le capteur « État » porte en attribut l'icône du livret correspondante.

Le code défaut de `realtime.txt` (champ 9) est rapproché de l'écran par sa
valeur brute : `04` → ERR 04. Ce rapprochement est déduit (le défaut 04 du
05/12 correspond à une perte de flamme, comme ERR 04) ; il reste à confirmer
pour les codes à deux chiffres (10, 11, 50, 60, 91 à 98).

Le code `37` du journal (`log.txt`) signifie « déverrouillage / acquittement de
l'erreur » (déduit). Il est documenté à titre d'information seulement : l'intégration
ne l'envoie jamais et ne propose ni commande ni bouton d'acquittement.

Ces ajouts sont en lecture seule : rien n'est écrit sur le poêle ni sur le FTP.

Les erreurs (ERR 01 à ERR 98, description et solutions), les icônes de l'écran,
l'entretien annuel et les schémas de branchement de la carte, retranscrits du
livret d'instructions, sont dans [`docs/LIVRET.md`](docs/LIVRET.md).
La source de ces données est
[`livret_fr.json`](custom_components/magic_stove/livret/livret_fr.json) ;
après une modification, régénérer la page avec `python3 tools/build_docs.py`.

## Historique

- **0.6.2** : bouton **← Retour au poêle** en haut de l'onglet « Poêle – livret »
  (paramètre `?retour=` pour revenir à une vue de tableau de bord).
- **0.6.1** : bouton **Visiter** sur la carte de l'appareil, qui ouvre l'onglet
  « Poêle – livret » ; aucun changement de comportement.
- **0.6.0** : codes du journal liés aux erreurs (01, 2A, 2E, 37) documentés,
  sans commande ; onglet « Poêle – livret » dans Home Assistant (une fiche par
  erreur, icônes, entretien, carte électronique), capteur « Défaut
  explication », explications du livret en attributs, alerte dans Réparations
  quand un défaut est signalé.
- **0.5.2** : données du livret (erreurs, icônes, entretien, branchements) et
  leur documentation ; aucun changement de comportement.
- **0.5.1** : identique à 0.5.0 (version de démonstration de la mise à jour).
- **0.5.0** : boutons Allumer / Éteindre et capteur « Allumé » ; marche/arrêt et
  bloc de paramètres recopiés depuis `realtime.txt` à chaque commande (un débit
  ne peut plus éteindre ou rallumer le poêle par erreur).
- **0.4.0** : réglage du débit (1–5, aucune écriture si déjà à la valeur) et du mode Auto/Manuel, capteur « Mode
  actuel », recopie de l'état réel avant chaque commande, nouvel essai
  automatique sur erreur FTP 550.
- **0.3.0** : télémétrie et consigne.

## Tests

```bash
pip install pytest
pytest tests

# Chargement dans un vrai Home Assistant (onglet, capteurs, alerte)
pip install pytest-homeassistant-custom-component home-assistant-frontend
pytest tests/ha -p pytest_homeassistant_custom_component -o asyncio_mode=auto -o pythonpath=.
```
