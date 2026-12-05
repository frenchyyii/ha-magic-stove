# Livret du poêle : erreurs, icônes et branchements

> Généré par `tools/build_docs.py` depuis [`livret_fr.json`](../custom_components/magic_stove/livret/livret_fr.json). Ne pas modifier à la main.

Source : Livret d'instructions Brahma Eco Base Pellet 1035 (Bestove), édition du 17/07/17, pages 42 à 46 (sections 16.3, 17, 18 et 19).

Retranscrit à partir de photos du livret papier. Le livret est bilingue (français / italien) ; le tableau de branchement de la carte WiFi (section 19) n'existe qu'en italien et a été traduit, le libellé d'origine est conservé dans « libelle_livret ». Les titres courts des erreurs (« titre ») ont été ajoutés pour l'affichage ; la description et les solutions sont celles du livret.

## Sommaire des erreurs

| Code | Erreur |
|---|---|
| [ERR 01](#err-01) | Dépression insuffisante (pressostat) |
| [ERR 02](#err-02) | Thermostat de sécurité (température limite) |
| [ERR 03](#err-03) | Échec d'allumage |
| [ERR 04](#err-04) | Perte de flamme (fumées trop froides) |
| [ERR 05 / ERR 50 / ERR 60](#err-05) | Coupure de courant |
| [ERR 06](#err-06) | Sonde des fumées |
| [ERR 07](#err-07) | Sonde ambiante |
| [ERR 08](#err-08) | Fumées trop chaudes |
| [ERR 09](#err-09) | Erreur de communication |
| [ERR 10](#err-10) | Logiciel de la carte électronique |
| [ERR 11](#err-11) | Vitesse d'aspiration des fumées |
| [ERR 91](#err-91) | Timeout serveur |
| [ERR 92](#err-92) | Serveur injoignable |
| [ERR 93](#err-93) | Erreur module WiFi |
| [ERR 94](#err-94) | Connexion à internet échouée |
| [ERR 95](#err-95) | Erreur de communication du serveur |
| [ERR 96](#err-96) | Connexion au point d'accès WiFi |
| [ERR 97](#err-97) | Erreur interne du panneau WiFi BTouch |
| [ERR 98](#err-98) | Initialisation du module WiFi |

## Erreurs

- À chaque fois que le poêle signale une erreur, l'écran affiche ERR.... et la touche 7 devient rouge.
- Pour interrompre l'erreur, appuyer sur la touche 7 pendant 3 à 5 secondes.
- Consulter le tableau d'erreurs / solutions ci-dessous.

**Codes du journal du poêle (log.txt)**

Ces codes ne figurent pas dans le livret : ils ont été relevés dans le journal du poêle (dernier champ de log.txt). Le drapeau marche/arrêt de realtime.txt (champ 8) est confirmé.

| Code | Signification | Statut | Remarque |
|---|---|---|---|
| `01` | Allumage | confirmé | Vu au rallumage du 05/12. |
| `2A` | Extinction | confirmé | Vu à l'extinction du 05/12. |
| `2E` | Enregistrement d'un défaut | déduit | Observé le 05/12 à 20 h 29 avec le défaut 04. |
| `37` | Déverrouillage / acquittement de l'erreur | déduit | Observé le 05/12 à 20 h 52. Information seulement : l'intégration n'envoie jamais cette valeur et ne propose aucune commande ni bouton pour acquitter une erreur. L'acquittement se fait sur le poêle (touche 7 pendant 3 à 5 s). |

<a id="err-01"></a>

### ERR 01 · Dépression insuffisante (pressostat)

Le pressostat a relevé une dépression inférieure au seuil. Cette situation est possible si la porte n'est pas fermée hermétiquement et si le tirage de la cheminée n'est pas régulier pour cause d'engorgement ou même en cas de conditions atmosphériques particulières.

**Solutions**

1. Vérifier l'état de fermeture de la porte.
2. Vérifier que rien ne bouche le conduit des fumées.
3. Vider le « T ».
4. Essayer de rallumer le poêle.
5. Si l'erreur se reproduit, contacter un centre d'assistance.

<a id="err-02"></a>

### ERR 02 · Thermostat de sécurité (température limite)

Le thermostat général a détecté une anomalie de température limite.

**Solutions**

1. Attendre le refroidissement et vérifier la propreté du poêle.
2. Dévisser le capuchon noir du thermostat de sécurité et appuyer sur le bouton pour réarmer.
3. Si l'erreur se reproduit, contacter un centre d'assistance.

<a id="err-03"></a>

### ERR 03 · Échec d'allumage

Cette alarme s'affiche après un non allumage. Le poêle lance automatiquement la procédure d'extinction. Les granulés dans le réservoir pourraient être épuisés.

**Solutions**

1. Ôter les granulés du brasero.
2. Aspirer le brasero, le cendrier et le foyer.
3. Effectuer une nouvelle tentative d'allumage.
4. En cas d'échec répété, contacter le centre d'assistance.

<a id="err-04"></a>

### ERR 04 · Perte de flamme (fumées trop froides)

Cette erreur s'affiche si, durant le fonctionnement, le poêle s'arrête et la température des fumées descend sous le seuil paramétré. Les granulés dans le réservoir pourraient être épuisés.

**Solutions**

1. Vérifier s'il y a des granulés dans le réservoir.
2. Aspirer le brasero et essayer un nouvel allumage.
3. Contacter un centre d'assistance.

<a id="err-05"></a>

### ERR 05 / ERR 50 / ERR 60 · Coupure de courant

Cette erreur s'affiche si la tension électrique est interrompue pendant le fonctionnement du poêle. Lorsque la tension électrique sera rétablie, l'aspiration des fumées et la ventilation fonctionneront au maximum. Après le refroidissement, la phase d'allumage démarre et le cycle de démarrage repart normalement. Si pendant la période d'interruption de la tension électrique la cheminée ne fonctionne pas correctement, le poêle pourrait dégager de la fumée.

> ℹ️ Le début de la première phrase est coupé sur la photo (« Cette ... est interrompue pendant le fonctionnement du poêle ») ; il a été complété.

**Solutions**

1. Rétablir la tension électrique dès que possible.

<a id="err-06"></a>

### ERR 06 · Sonde des fumées

Anomalie au niveau de la sonde des fumées. Le poêle lance la procédure d'extinction.

**Solutions**

1. Contacter un centre d'assistance.

<a id="err-07"></a>

### ERR 07 · Sonde ambiante

Anomalie au niveau de la sonde ambiante. Le poêle lance la procédure d'extinction.

**Solutions**

1. Vérifier dans le menu option si PROBE=INTERNAL.
2. Contacter un centre d'assistance.

<a id="err-08"></a>

### ERR 08 · Fumées trop chaudes

La température des fumées dépasse la valeur limite. Le poêle lance la procédure d'extinction.

**Solutions**

1. Contacter un centre d'assistance.

<a id="err-09"></a>

### ERR 09 · Erreur de communication

Erreur de communication.

**Solutions**

1. Contacter un centre d'assistance.

<a id="err-10"></a>

### ERR 10 · Logiciel de la carte électronique

Erreur de fonctionnement du logiciel sur la carte électronique.

**Solutions**

1. Contacter un centre d'assistance.

<a id="err-11"></a>

### ERR 11 · Vitesse d'aspiration des fumées

Erreur de vitesse d'aspiration des fumées.

**Solutions**

1. Contacter un centre d'assistance.

<a id="err-91"></a>

### ERR 91 · Timeout serveur

Cette erreur apparaît quand le serveur a mis trop de temps à répondre ; la communication avec l'écran WiFi est trop lente ou impossible.

**Solutions**

1. Vérifier votre connexion au réseau internet.

<a id="err-92"></a>

### ERR 92 · Serveur injoignable

La communication avec l'écran WiFi est impossible.

**Solutions**

1. Vérifier votre connexion au réseau internet.

<a id="err-93"></a>

### ERR 93 · Erreur module WiFi

Cette erreur apparaît si le module WiFi ne communique pas ou si la version du module n'est pas adaptée.

**Solutions**

1. Le WiFi ne peut pas fonctionner. Effectuer un RESET de l'écran WiFi BTouch.
2. Si l'erreur se répète, contacter l'assistance.

<a id="err-94"></a>

### ERR 94 · Connexion à internet échouée

La cause de cette erreur est le point d'accès à internet qui n'est pas connecté.

**Solutions**

1. En général cette erreur se résout toute seule.
2. Vérifiez que la position de l'écran WiFi BTouch permette de capter le signal WiFi.

<a id="err-95"></a>

### ERR 95 · Erreur de communication du serveur

L'écran WiFi BTouch est connecté à internet, mais la procédure de communication avec le serveur a été interrompue.

**Solutions**

1. En général cette erreur se résout toute seule.
2. Vérifiez que la position de l'écran WiFi BTouch permette de capter le signal WiFi.

<a id="err-96"></a>

### ERR 96 · Connexion au point d'accès WiFi

Erreur de connexion au point d'accès WiFi. L'écran WiFi BTouch n'a pas réussi à se connecter au point d'accès.

**Solutions**

1. En général cette erreur se résout toute seule.
2. Vérifiez que la position de l'écran WiFi BTouch permette de capter le signal WiFi.

<a id="err-97"></a>

### ERR 97 · Erreur interne du panneau WiFi BTouch

Erreur interne du panneau WiFi BTouch.

**Solutions**

1. Contacter un centre d'assistance.

<a id="err-98"></a>

### ERR 98 · Initialisation du module WiFi

Erreur d'initialisation du module WiFi.

**Solutions**

1. Cette erreur affecte le bon fonctionnement du WiFi. Effectuez un reset de l'écran WiFi BTouch.
2. Si l'erreur persiste, contacter l'assistance.

## Icônes de l'écran

| Icône | Symbole | Signification | État dans Home Assistant |
|---|---|---|---|
| PRE-PURGE | ventilateur | Pré-ventilation | Preventilation |
| IGNITION | éclair | Mise en marche / chargement du pellet | Allumage |
| WARM-UP | flamme | Stabilisation de la flamme | Prechauffage |
| FLAME ON | flamme | Flamme stable | Combustion |
| ECON | flamme | Fonctionnement Éco (puissance au minimum) | Mode economique |
| TEMP. OK | — | Température ambiante atteinte | — |
| NO TIMER | — | Mode AUTO activé mais sans programme | — |
| TIMER | horloge | Mode AUTO activé avec programme | — |
| COOLING | ventilateur | Arrêt (refroidissement) | Refroidissement |
| FLAME ON | brosse | Phase de nettoyage du brasier | Nettoyage |
| — | thermomètre | Surchauffe | Surchauffe |
| SERVICE | clé | Demande d'entretien — Le poêle a atteint 2000 heures de fonctionnement : faire effectuer l'entretien par un professionnel (section 16.3). | — |
| — | sablier | Attendre refroidissement | — |
| — | croix | Pour les poêles avec le WiFi : absence de connexion | — |
| — | ondes WiFi | Pour les poêles avec le WiFi : connexion OK | — |
| — | maison | Pour les poêles avec le WiFi : une modification a été effectuée par le biais de l'écran WiFi (attente environ 1 minute) | — |
| — | coche | Pour les poêles avec le WiFi : une modification a été effectuée par le biais de l'application (attente environ 1 minute) | — |

## Entretien annuel (section 16.3)

En fin de saison de chauffe, et toutes les 2000 h, il est nécessaire de faire appel à votre installateur ou à un autre professionnel du chauffage pour effectuer l'entretien annuel du poêle et le ramonage du conduit.

- Nettoyage des échangeurs.
- Nettoyage complet et examen de tous les composants de l'appareil.
- Ramonage du conduit de cheminée. Selon les règlements sanitaires départementaux, il est possible que deux ramonages annuels (dont un pendant la saison de chauffe) soient imposés.
- Le professionnel devra remettre un certificat de ramonage à l'usager.
- Vider le réservoir de tous granulés pour éviter une prise d'humidité qui peut, au prochain allumage, provoquer le blocage du système d'alimentation en combustible.
- Aspirer les résidus de granulés et la sciure dans le fond du réservoir.
- ATTENTION : toutes les opérations d'entretien et de nettoyage se font OBLIGATOIREMENT avec l'appareil hors tension et complètement froid.

> ⚠️ L'entretien annuel et les ramonages sont obligatoires et doivent être réalisés par un professionnel.
> ⚠️ Si votre poêle affiche l'icône clé (SERVICE), il indique qu'il a atteint les 2000 heures de fonctionnement. Vous devez faire effectuer un entretien par un professionnel.

## Schéma de branchement de la carte (section 18)

> ℹ️ Sur la photo, la colonne « Connexion / Composant » est décalée d'une ligne par rapport aux sigles ; l'alignement ci-dessous suit le schéma (ACC = bougie, COCLEA = vis sans fin, FUMI = fumées, SCAMB. = échangeur).

| Connecteur | Type | Sigle | Connexion / composant |
|---|---|---|---|
| J6 | Line | ALIMENT. F. N. | Alimentation carte 230 V |
| J1 | gnd | TERRA | Connexion terre |
| J5 | out 230 | ACC | Bougie d'allumage |
| J5 | out 230 | M. COCLEA | Moteur vis sans fin |
| J6 | out 230 | M. FUMI | Moteur fumées |
| J6 | out 230 | M. SCAMB. | Ventilateur échangeur |
| J5 | (I) | P.A. | Dépressostat |
| J5 | (I) | T.S. | Thermostat de sécurité réservoir |
| J4 | I | TC1 | Sonde des fumées |
| J2 | I | ENCODER | Encodeur ventilateur des fumées (GND, +5V, HALL) |
| J9 | I/O | DISPLAY | Écran |
| J4 | I | THERM. | Thermostat d'ambiance (sur demande) |
| — | — | FUSIBILE | Fusible de 3,15 A |

## Schéma de branchement de la carte des poêles WiFi (section 19)

Modèle : Brahma Eco Base Pellet 1035, 230 VAC 50 Hz.

> ℹ️ Tableau d'origine en italien, traduit. Le libellé du livret est dans « libelle_livret ».

| Connecteur | Type | Broches | Connexion / composant | Libellé du livret |
|---|---|---|---|---|
| J1 | Stelvio | 1 | Connexion de terre fonctionnelle | Connessione di terra funzionale |
| J1 | Stelvio | 2 | Connexion du neutre | Connessione di neutro |
| J1 | Stelvio | 3 | Connexion de la ligne (phase) | Connessione di linea |
| J4 | Lumberg | 4 | Neutre de l'allumeur (résistance) | Neutro accenditore (RESISTENZA) |
| J4 | Lumberg | 5 | Phase non filtrée de l'allumeur (résistance) | Fase, non filtrata, accenditore (RESISTENZA) |
| J7 | Lumberg | 6 | Phase filtrée | Fase filtrata |
| J7 | Lumberg | 6-13 | TS (thermostat de sécurité) | TS (termostato di sicurezza) |
| J7 | Lumberg | 7 | Neutre filtré, vis sans fin | Neutro filtrato, COCLEA |
| J7 | Lumberg | 8 | Phase filtrée, vis sans fin | Fase filtrata, COCLEA |
| J7 | Lumberg | 9 | Neutre filtré, échangeur | Neutro filtrato, SCAMBIATORE |
| J7 | Lumberg | 10 | Neutre filtré, ventilateur des fumées | Neutro filtrate VENTILATORE FUMI |
| J7 | Lumberg | 11-12 | APS (pressostat d'air) | APS (pressostato aria) |
| J3 | Lumberg | 33-37 | Communication avec le BTouch | Comunicazione con Btouch |
| J9 | Lumberg | 25-26 | Température ambiante (sonde NTC) | Room temp (sonda NTC) |
| J8 | Lumberg | 23-24 | Thermocouple des fumées (type J) | Termocoppia fumi (Tipo J) |
| J5 | Lumberg | 18 | GND (encodeur du ventilateur des fumées) | GND |
| J5 | Lumberg | 17 | +5 V (encodeur du ventilateur des fumées) | +5V |
| J5 | Lumberg | 16 | Capteur à effet Hall du ventilateur | (HALL SENSORE FAN) |
| J13 | Faston | — | Connexion de terre fonctionnelle | Connessione di terra funzionale |
