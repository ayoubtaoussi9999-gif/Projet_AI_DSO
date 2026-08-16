-- Export du referentiel des ordres de travail

BEGIN TRANSACTION;
CREATE TABLE cas (
	id INTEGER NOT NULL, 
	code VARCHAR NOT NULL, 
	nom VARCHAR NOT NULL, 
	description TEXT, 
	ordre INTEGER, 
	actif BOOLEAN, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (code)
);
INSERT INTO "cas" VALUES(1,'K1','Changement de captation','Migration de la source de captation d''un ou plusieurs services.',1,1,'2026-05-05 08:38:13.793268','2026-05-05 08:38:13.793271');
INSERT INTO "cas" VALUES(2,'K2','Create1 (new G) : OTT & IPTV',NULL,2,1,'2026-07-15 13:10:44.110247','2026-07-15 13:10:44.110253');
INSERT INTO "cas" VALUES(3,'K3','Create2 (existing G)',NULL,3,1,'2026-07-15 13:33:52.007357','2026-07-15 13:33:52.007361');
INSERT INTO "cas" VALUES(4,'K4','Stop1 (end G) : arret complet',NULL,NULL,1,NULL,NULL);
INSERT INTO "cas" VALUES(5,'K5','Stop2 (G remains) : arret partiel',NULL,NULL,1,NULL,NULL);
INSERT INTO "cas" VALUES(6,'K6','Rename : renommage',NULL,NULL,1,NULL,NULL);
CREATE TABLE logs_predictions (
	id INTEGER NOT NULL, 
	horodatage DATETIME, 
	titre TEXT, 
	description TEXT, 
	commentaire TEXT, 
	cas_predit VARCHAR, 
	type_dso_predit VARCHAR, 
	confiance INTEGER, 
	complexite VARCHAR, 
	niveau_validation VARCHAR, 
	nb_programmes INTEGER, 
	nb_ots INTEGER, 
	duree_sec INTEGER, 
	cas_corrige VARCHAR, 
	type_dso_corrige VARCHAR, 
	sous_type_choisi VARCHAR, 
	corrige_par_humain BOOLEAN, 
	date_correction DATETIME, 
	PRIMARY KEY (id)
);
CREATE TABLE ot (
	id INTEGER NOT NULL, 
	numero_affiche VARCHAR NOT NULL, 
	intitule TEXT NOT NULL, 
	type_objet TEXT, 
	equipe_cible VARCHAR, 
	type_dso VARCHAR, 
	quand_utiliser TEXT, 
	champs_variables JSON, 
	contenu_modele TEXT, 
	actif BOOLEAN, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id)
);
INSERT INTO "ot" VALUES(1,'K1-01','Acquisition du flux étape 1 : OT GCXN',NULL,'Globecast / GCXN (Acquisition)','K1','Infos à fournir : Nom flux ; 1+1 ou 1+0 ; Provider SRT Gateway IP ; mode (Caller/Listener) ; latence ; débit ; encryption/passphrase
Sortie attendue : Globecast SRT Gateway IP (NimbraEdge) ; SRT Port ; confirmation session SRT établie ; bonne réception du flux','["NOM_FLUX", "1+1 ou 1+0", "PROVIDER_SRT_GW_IP", "Caller / Listener", "XX ms", "XX Mbps"]','Attention : vérifier si nous sommes en 1+1 ou 1+0

Bonjour,

Dans le cadre de la création du flux [NOM_FLUX] en [1+1 ou 1+0], merci de bien vouloir procéder à la mise en place de l''acquisition via SRT selon les paramètres SRT suivants :
- Provider SRT Gateway IP : [PROVIDER_SRT_GW_IP]
- Provider SRT Connection Mode : [Caller / Listener]
- Globecast SRT Gateway IP : A définir
- SRT Port : A définir
- Globecast SRT Connection Mode : [Caller / Listener]
- Latence : [XX ms]
- Débit estimé : [XX Mbps]
- Encryption : None / si yes ajouter passphrase

Merci en retour de l''OT, de bien vouloir nous confirmer la complétude de l''opération :
- En nous transmettant le Globecast SRT Gateway IP (adresses NimbraEdge) et le SRT Port pour autorisation émetteur SRT client.
- En nous confirmant la configuration et l''établissement de la session SRT conformément aux paramètres définis.
- Et en contrôlant la bonne réception du flux.

Merci pour vos actions.',1,'2026-07-05 21:06:42.653453','2026-07-05 21:06:42.653460');
INSERT INTO "ot" VALUES(2,'K1-02','Acquisition du flux étape 2 : OT IP (autorisation firewall SRT)',NULL,'Réseau / Sécurité IP','K1','Infos à fournir : Nom chaîne ; IP publique client ; port SRT Globecast ; SRT Caller/Listener
Sortie attendue : Confirmation autorisation firewall et trafic entrant client OK','["NOM_CHAINE", "IP_PUBLIQUE_CLIENT", "PORT_SRT"]','Attention : vérifier si nous sommes en 1+1 ou 1+0

Bonjour,

Dans le cadre de l''acquisition du flux SRT [NOM_CHAINE], pourriez-vous s''il vous plaît autoriser, au niveau de la règle firewall (access list), l''adresse IP publique suivante du client : [IP_PUBLIQUE_CLIENT], afin qu''il puisse initier la connexion vers nos équipements.

Les paramètres sont les suivants :
- SRT Caller : Client
- SRT Listener : Globecast
- Port SRT Globecast : [PORT_SRT]

Merci de bien vouloir autoriser le trafic entrant du client vers nos adresses NimbraEdge sur le port défini.

En retour d''OT, merci de nous confirmer la complétude de l''opération, en validant que le trafic est bien autorisé et que l''adresse IP du client n''est pas bloquée par les règles firewall.

Merci par avance pour votre support.',1,'2026-07-05 21:06:42.656125','2026-07-05 21:06:42.656133');
INSERT INTO "ot" VALUES(3,'K1-03','Média Ops : Qualification + Préparation config migration',NULL,'Média Ops','K1','Infos à fournir : Parcours (main/backup), IP Source, IP Multicast, Media Port ; plateformes alimentées (CPF-401, PFS-501) ; date TP ; réf TP
Sortie attendue : Confirmation conformité signal source (pas d''erreur P1/P2) ; captures d''écran qualification sur 2 parités','["IP_SRC_MAIN", "IP_MCAST_MAIN", "PORT_MAIN", "IP_SRC_BACKUP", "IP_MCAST_BACKUP", "PORT_BACKUP", "CPF-401, PFS-501 ...", "DATE_TP", "REF_TP"]','Bonjour,

Merci de bien vouloir procéder, dans un premier temps, à la qualification du flux suivant :

| Parcours | IP Source | IP Multicast | Media Port |
| POPIX (main)   | [IP_SRC_MAIN]   | [IP_MCAST_MAIN]   | [PORT_MAIN] |
| POPIX (backup) | [IP_SRC_BACKUP] | [IP_MCAST_BACKUP] | [PORT_BACKUP] |

Dans un second temps, merci de préparer la migration / l''abonnement des nouvelles contributions aux sources alimentant actuellement la plateforme [CPF-401, PFS-501 ...]. Migration qui aura lieu le [DATE_TP] lors du TP de référence : [REF_TP].

En retour d''OT, merci de bien vouloir :
- Nous confirmer la conformité du signal source (absence d''erreurs de priorité 1 et 2),
- Nous transmettre les captures d''écran de la qualification du flux sur les deux parités.

Merci par avance pour votre prise en charge.
Excellente journée à vous.',1,'2026-07-05 21:06:42.658940','2026-07-05 21:06:42.658945');
INSERT INTO "ot" VALUES(4,'K1-04','Mise à jour Supervision',NULL,'Supervision (NOC)','K1','Infos à fournir : Nom chaîne ; réf TP ; new/old IP src, IP mcast, port ; liste CMS ID + nom service + typologie
Sortie attendue : Confirmation de la mise à jour supervision','["NOM_CHAINE", "REF_TP", "NEW_IP_SRC", "NEW_IP_MCAST", "NEW_PORT", "OLD_IP_SRC", "OLD_IP_MCAST", "OLD_PORT", "CMS_ID_1", "SVC_1", "CMS_ID_2", "SVC_2", "TYPO_2"]','Bonjour,

Date de réalisation souhaitée : J-1 TP

Pourriez-vous, s''il vous plaît, procéder à la mise à jour de la supervision de la chaîne [NOM_CHAINE], suite à un changement d''acquisition prévu lors du TP : [REF_TP].

Les paramètres de l''ancienne et de la nouvelle acquisition sont les suivants :

| New ACQ IP Src | New ACQ IP Mcast | New port | Old ACQ IP Source | Old ACQ IP Mcast | Old port |
| [NEW_IP_SRC]   | [NEW_IP_MCAST]   | [NEW_PORT] | [OLD_IP_SRC]    | [OLD_IP_MCAST]   | [OLD_PORT] |

Vous trouverez ci-dessous les CMS ID, les noms de services et leurs typologies associées :

| CMS ID | Nom du service | Typologie |
| [CMS_ID_1] | [SVC_1] | Standard (QoS) / Premium (QoE) |
| [CMS_ID_2] | [SVC_2] | [TYPO_2] |

Merci d''avance pour votre prise en charge et votre retour une fois la supervision activée.
Excellente journée à vous,',1,'2026-07-05 21:06:42.659842','2026-07-05 21:06:42.659847');
INSERT INTO "ot" VALUES(5,'K1-05','Mise à jour BTDOC + archivage ancienne version (SAT => SRT)',NULL,'BTDOC','K1','Infos à fournir : Nom flux ; lien schéma BTDOC ; paramètres SRT main/backup (IP, password, mode) ; date cible
Sortie attendue : Schéma BTDOC, parcours NMS, SharePoint et CMS ID mis à jour ; ancienne version archivée','["NOM_FLUX", "LIEN_BTDOC", "IP", "PWD", "MODE", "\u00e9diteur / broadcaster", "LIEN_MODELE", "DATE"]','Bonjour,

Merci beaucoup de bien vouloir procéder à la mise à jour des éléments suivants :
- CMS ID,
- Schémas BTDOC,
- Parcours NMS,
- Espaces SharePoint Client,

Correspondant aux flux [NOM_FLUX] suite à un changement de captation SAT vers SRT.

Le schéma BTDOC associé au flux est disponible via le lien ci-après : [LIEN_BTDOC]

Nous devons mettre à jour les éléments suivants :
- Provider SRT main serveur : [IP] et password : [PWD]
- Provider SRT Connection Mode : [MODE]
- Globecast SRT Connection Mode : [MODE]
- Provider SRT backup serveur : [IP] et password : [PWD]
- Globecast SRT main serveur : [IP]
- Globecast SRT backup serveur : [IP]

Livraison des flux en SRT par [éditeur / broadcaster] (1+1 ou 1+0) -> sécurisation sur GW-TH2/PAR2-vDCM 1/11 et GW-PAR2/TH2-vDCM 12/2.

Pour faciliter la réalisation du schéma : [LIEN_MODELE]

Date de réalisation souhaitée : [DATE].

Merci par avance pour votre aide et votre réactivité.',1,'2026-07-05 21:06:42.661003','2026-07-05 21:06:42.661008');
INSERT INTO "ot" VALUES(6,'K1-06','Check d''adresses IP avant la purge ou dépose de l''ancienne captation SAT',NULL,'Équipe SAT','K1','Infos à fournir : Liste des IP de l''ancienne captation SAT (PJ) ; nom flux
Sortie attendue : Confirmation que les IPs ne sont plus utilisées ; OK pour purge','["NOM_FLUX"]','Bonjour,

Pourriez-vous, s''il vous plaît, vérifier que les adresses IP listées (en pièce jointe ou ci-dessous) correspondant à l''ancienne captation SAT du flux [NOM_FLUX] ne sont plus utilisées, afin que nous puissions procéder à leur purge / dépose ?

Merci de bien vouloir nous confirmer toute anomalie constatée.

Bien cordialement,',1,'2026-07-05 21:06:42.663455','2026-07-05 21:06:42.663462');
INSERT INTO "ot" VALUES(7,'K1-07','Dépose / nettoyage des configurations DVB',NULL,'DVB','K1','Infos à fournir : Nom flux ; réf TP ; PDS (plan de service) des services à déposer
Sortie attendue : PDS mis à jour ; confirmation dépose effectuée','["NOM_FLUX", "REF_TP"]','Bonjour,

Pourriez-vous, s''il vous plaît, procéder à la dépose des services associés au flux [NOM_FLUX] sur les VDCM Gateways, à la suite du changement d''acquisition réalisé lors du TP : [REF_TP] ?

Attention, les services en exploitation ne doivent pas être déposés.

L''équipe réseau a vérifié au préalable que les adresses IP source et multicast en sortie des gateways ne sont pas utilisées. Vous pouvez donc supprimer la configuration de ces anciens services.

Vous trouverez en pièce jointe ou ci-dessous le plan de service (PDS) récapitulatif des services à déposer.

Merci de bien vouloir mettre à jour le PDS et de nous confirmer une fois la dépose effectuée.

Excellente journée. Bien cordialement,',1,'2026-07-05 21:06:42.664432','2026-07-05 21:06:42.664437');
INSERT INTO "ot" VALUES(8,'K1-08','Check d''adresses IP 1 avant la purge de l''ancienne captation IP par DVB',NULL,'DVB / Réseau','K1','Infos à fournir : Liste des IPs à vérifier (PJ)
Sortie attendue : Confirmation que les IPs ne sont plus utilisées','[]','Bonjour,

Merci de bien vouloir vérifier que les adresses recensées (PJ ou ci-dessous) ne sont plus utilisées par des équipements, afin que nous puissions procéder à la dépose des anciennes acquisitions des services associés.

Merci par avance pour votre aide.
Bien cordialement,',1,'2026-07-05 21:06:42.665915','2026-07-05 21:06:42.665921');
INSERT INTO "ot" VALUES(9,'K1-09','Recette MCR',NULL,'MCR (Recette)','K1','Infos à fournir : Nom chaîne ; fiche recette service (PJ)
Sortie attendue : PV de recette','["NOM_CHAINE"]','Bonjour,

Merci de bien vouloir effectuer la recette du changement d''acquisition de la chaine [NOM_CHAINE].

Je vous joins la fiche recette service en PJ.

Merci beaucoup pour vos actions et votre réactivité.
Bien cordialement',1,'2026-07-05 21:06:42.667424','2026-07-05 21:06:42.667429');
INSERT INTO "ot" VALUES(10,'K1-10','Média Ops : Qualification',NULL,'Média Ops','K1','Infos à fournir : Site (main/backup) ; nom du flux ; IP Source ; IP Multicast ; Media port
Sortie attendue : Conformité signal ; captures d''écran qualification 2 parités','["FLUX_1", "IP_SRC", "IP_MCAST", "PORT", "FLUX_2"]','Bonjour,

Merci de bien vouloir procéder à la qualification des flux / programmes suivants :

| Site                  | Nom du Flux | IP Source | IP Multicast | Media port |
| Parcours main         | [FLUX_1]    | [IP_SRC]  | [IP_MCAST]   | [PORT]     |
| Parcours backup       | [FLUX_2]    | [IP_SRC]  | [IP_MCAST]   | [PORT]     |

En retour d''OT, merci de :
- Nous préciser la conformité du signal source : absence d''erreur de priorité 1 et 2,
- Nous envoyer les captures d''écran de la qualification des flux sur les deux parités.

Merci et excellente journée à vous.',1,'2026-07-05 21:06:42.668905','2026-07-05 21:06:42.668910');
INSERT INTO "ot" VALUES(11,'K1-11','Média Ops : Préparation des config et du TP',NULL,'Média Ops','K1','Infos à fournir : Réf OT qualification ; date TP ; réf TP ; DSO (PJ)
Sortie attendue : Confirmation sécurisation VDCM Gateways ; type d''impact pendant le TP','["REF_OT_QUALIF", "DATE_TP", "REF_TP"]','Bonjour,

L''OT de qualification a été réalisé (réf : [REF_OT_QUALIF]).

Merci s''il vous plaît de bien vouloir procéder à la sécurisation sur les VDCM Gateways de l''acquisition, afin de mettre en place le mécanisme de gestion de panne et préparer le script Lambda pour le changement de captation qui aura lieu le [DATE_TP] lors du TP de référence : [REF_TP].

Pour les détails de contribution et de production des services, merci de consulter la DSO ci-jointe.

En retour de l''OT, merci de bien vouloir nous confirmer la complétude de l''opération, les VDCMs Gateways sur lesquels la sécurisation a été mise en place et le type d''impact que nous aurons durant le TP.

Bien cordialement,',1,'2026-07-05 21:06:42.670567','2026-07-05 21:06:42.670575');
INSERT INTO "ot" VALUES(12,'K1-12','Mise à jour BTDOC + Archivage de l''ancienne version (SAT => SAT)',NULL,'BTDOC','K1','Infos à fournir : Nom chaîne ; satellite (SATCOM, position) ; transpondeur ; fréquence, polarisation, modulation, SR, FEC, cryptage, N° carte, service name, PID video/audio, SID ; lien BTDOC ; date
Sortie attendue : Schéma BTDOC, NMS, SharePoint mis à jour ; ancienne version archivée','["NOM_CHAINE", "NUM", "POS", "TP", "LIEN_BTDOC", "FREQ", "H/V", "SR", "FEC", "N_CARTE", "SVC_NAME", "PID_V", "PID_A", "SID", "DATE"]','Bonjour,

Merci de bien vouloir procéder à la mise à jour du schéma BTDOC, du parcours NMS ainsi que du SharePoint Client pour la chaîne [NOM_CHAINE], suite à un changement de captation satellite. Le nouveau satellite est SATCOM [NUM] ([POS]°E), avec le transpondeur n°[TP].

Ci-joint :
- Le nouveau tableau contenant les informations à mettre à jour,
- Le schéma BTDOC du flux : [LIEN_BTDOC],
- L''annexe technique détaillant l''ancienne et la nouvelle captation.

Nouvelles caractéristiques techniques de la captation :
| Fréquence       | [FREQ] MHz |
| Polarisation    | [H/V]      |
| Modulation type | 8 PSK - DVB-S2 |
| Format-gestion  | 16/9 |
| Inv Spectre     | Automatic |
| SR              | [SR] Mbauds |
| FEC             | [FEC] |
| Cryptage        | clair |
| N° Carte        | [N_CARTE] |
| Mode sélection  | Service |
| Service Name    | [SVC_NAME] |
| PID Video       | [PID_V] |
| PID Audio       | [PID_A] |
| SID             | [SID] |

Date de réalisation souhaitée : [DATE].',1,'2026-07-05 21:06:42.672012','2026-07-05 21:06:42.672018');
INSERT INTO "ot" VALUES(13,'K1-13','Acquisition IP : Autorisation du flux à circuler sur POPIX',NULL,'Acquisition IP (xCO/POPIX)','K1','Infos à fournir : Éditeur/broadcaster ; 1+1 ou 1+0 ; débit total (Mbps) ; nom flux ; IP Source ; IP Multicast (parité paire et impaire)
Sortie attendue : Rate policy mise à jour ; flux routé sur POPIX ; horodatage ; anomalies ; nouvelle policy rate','["\u00e9diteur/broadcaster", "X", "NOM_FLUX", "IP_SRC", "IP_MCAST"]','Bonjour,

Pourriez-vous procéder à l''acquisition et à l''autorisation du flux suivant sur les xCOs avec [éditeur/broadcaster], sur les sources TH2 (POPIX impair ou pair) et/ou PAR2 (POPIX pair ou impair) - nous sommes en 1+1 ou 1+0.

Étapes à réaliser :
1- Vérifier la rate policy, la mettre à jour et confirmer qu''il existe suffisamment de capacitaire pour l''acquisition. Le débit total du flux à autoriser est de [X] Mbps.
2- Sur la parité impaire, autoriser le flux suivant sur POPIX :
   Nom du flux : [NOM_FLUX] / IP Source : [IP_SRC] / IP Multicast : [IP_MCAST]
3- Sur la parité paire, autoriser le flux suivant sur POPIX :
   Nom du flux : [NOM_FLUX] / IP Source : [IP_SRC] / IP Multicast : [IP_MCAST]

Contrôles à effectuer : vérifier le routage POPIX et l''absence d''alarme critique.

Retour attendu après l''OT : horodatage des opérations, anomalies éventuelles, nouvelle policy rate.',1,'2026-07-05 21:06:42.673770','2026-07-05 21:06:42.673777');
INSERT INTO "ot" VALUES(14,'K1-14','Média Ops : Qualification',NULL,'Média Ops','K1','Infos à fournir : Site (TH2/PAR2 main/secours) ; nom flux ; IP src/mcast/port
Sortie attendue : Conformité signal ; captures qualification','["FLUX_1", "IP_SRC", "IP_MCAST", "PORT", "FLUX_2"]','Bonjour,

Merci de bien vouloir procéder à la qualification des flux / programmes suivants :

| Site                       | Nom du Flux | IP Source | IP Multicast | Media port |
| TH2 ou PAR2 (main)         | [FLUX_1]    | [IP_SRC]  | [IP_MCAST]   | [PORT]     |
| TH2 ou PAR2 (main)         | [FLUX_2]    | [IP_SRC]  | [IP_MCAST]   | [PORT]     |
| TH2 ou PAR2 (secours)      | [FLUX_1]    | [IP_SRC]  | [IP_MCAST]   | [PORT]     |
| TH2 ou PAR2 (secours)      | [FLUX_2]    | [IP_SRC]  | [IP_MCAST]   | [PORT]     |

En retour d''OT :
- Préciser la conformité du signal source (absence d''erreur de priorité 1 et 2),
- Envoyer les captures d''écran de la qualification sur les deux parités.

Bien cordialement,',1,'2026-07-05 21:06:42.675083','2026-07-05 21:06:42.675089');
INSERT INTO "ot" VALUES(15,'K1-15','Mise à jour BTDOC + archivage (SAT => IP)',NULL,'BTDOC','K1','Infos à fournir : Nom flux ; lien BTDOC ; parcours cible (TH2/PAR2, GW-vDCM, CPF/PFS, RBCI/MID) ; services IPTV/OTT ; date
Sortie attendue : Schéma BTDOC, NMS, SharePoint mis à jour','["NOM_FLUX", "LIEN_BTDOC", "\u00c9diteur", "SVC", "LIEN_MODELE", "DATE"]','Bonjour,

Merci beaucoup de bien vouloir procéder à la mise à jour des éléments suivants :
- CMS ID,
- Schémas BTDOC,
- Parcours NMS,
- Espaces SharePoint Client,

Correspondant aux flux [NOM_FLUX] suite à un changement de captation SAT vers IP.

Le schéma BTDOC associé au flux : [LIEN_BTDOC]

Parcours technique cible :
[Éditeur] -> livraison à TH2/PAR2 -1/11 et/ou TH2/PAR2 -2/12 (1+1 ou 1+0) -> sécurisation sur GW-TH2/PAR2-vDCM 1/11 et GW-TH2/PAR2-vDCM 2/12 -> CPF-401 ou PFS-501 -> réseau RBCI Client (IPTV) pour les services [SVC] et/ou MID Client (OTT) pour les services [SVC].

Modèle de schéma : [LIEN_MODELE]
Date de réalisation souhaitée : [DATE].',1,'2026-07-05 21:06:42.676982','2026-07-05 21:06:42.676990');
INSERT INTO "ot" VALUES(16,'K1-16','Mise à jour BTDOC + archivage (SRT => IP)',NULL,'BTDOC','K1','Infos à fournir : Nom flux ; lien BTDOC ; parcours cible IP ; services IPTV/OTT ; date
Sortie attendue : Schéma BTDOC, NMS, SharePoint mis à jour','["NOM_FLUX", "LIEN_BTDOC", "\u00c9diteur", "LIEN_MODELE", "DATE"]','Bonjour,

Merci beaucoup de bien vouloir procéder à la mise à jour des éléments suivants :
- CMS ID,
- Schémas BTDOC,
- Parcours NMS,
- Espaces SharePoint Client,

Correspondant aux flux [NOM_FLUX] suite à un changement de captation SRT vers IP.

Schéma BTDOC : [LIEN_BTDOC]

Parcours cible :
[Éditeur] -> livraison à TH2/PAR2 -1/11 et/ou TH2/PAR2 -2/12 (1+1 ou 1+0) -> sécurisation sur GW-TH2/PAR2-vDCM 1/11 et GW-TH2/PAR2-vDCM 2/12 -> CPF-401 ou PFS-501 -> réseau RBCI Client (IPTV) et/ou MID Client (OTT).

Modèle : [LIEN_MODELE]
Date de réalisation souhaitée : [DATE].',1,'2026-07-05 21:06:42.678733','2026-07-05 21:06:42.678740');
INSERT INTO "ot" VALUES(17,'K1-17','Check d''adresses IP 2 avant la purge de l''ancienne captation par GCXN',NULL,'GCXN / Globecast','K1','Infos à fournir : Liste IP ancienne captation GCXN/SRT ; nom flux
Sortie attendue : Confirmation non-utilisation ; OK pour purge','["NOM_FLUX"]','Bonjour,

Pourriez-vous, s''il vous plaît, vérifier que les adresses IP correspondant à l''ancienne captation GCXN/SRT du flux [NOM_FLUX] (listées en PJ) ne sont plus utilisées, afin de procéder à leur purge ?

Merci de nous remonter toute anomalie.
Bien cordialement,',1,'2026-07-05 21:06:42.679971','2026-07-05 21:06:42.679979');
INSERT INTO "ot" VALUES(18,'K1-18','Mise à jour BTDOC + archivage (IP => IP)',NULL,'BTDOC','K1','Infos à fournir : Nom flux ; lien BTDOC ; éléments à mettre à jour (datacenters, sécurisation VDCM, profil/débit) ; date
Sortie attendue : BTDOC, NMS, SharePoint mis à jour','["NOM_FLUX", "LIEN_BTDOC", "LIEN_MODELE", "DATE"]','Bonjour,

Merci de bien vouloir procéder à la mise à jour des éléments suivants :
- CMS ID,
- Schémas BTDOC,
- Parcours NMS,
- Espaces SharePoint Client,

Correspondant aux flux [NOM_FLUX] suite à un changement de captation.

Schéma BTDOC : [LIEN_BTDOC]

Éléments à mettre à jour : [adapter selon la demande : changement de datacenters, changement de sécurisation sur les VDCMs gtw, acquisition d''un flux de profil ou de débit différent ...]

Modèle de schéma : [LIEN_MODELE]
Date de réalisation souhaitée : [DATE].',1,'2026-07-05 21:06:42.681192','2026-07-05 21:06:42.681198');
INSERT INTO "ot" VALUES(19,'K1-19','Check d''adresses IP 2 avant la purge de l''ancienne captation IP par l''IP',NULL,'Acquisition IP (xCO/POPIX)','K1','Infos à fournir : Liste IP source/mcast d''entrée POPIX du flux ; fournisseur ; parité TH2/PAR2
Sortie attendue : Suppression IPs sur xCO confirmée ; anomalies et alertes remontées','["NOM_FLUX", "fournisseur", "impair/pair"]','Bonjour,

Pourriez-vous, s''il vous plaît, vérifier que les adresses IP source et multicast d''entrée autorisées à circuler dans POPIX pour le flux [NOM_FLUX] (listées ci-dessous) ne sont plus utilisées ?

Dans le cas où elles ne le seraient plus, merci de procéder à la suppression de ces IPs sur le xCO, avec [fournisseur], sur la source TH2 POPIX [impair/pair] et/ou PAR2 POPIX [impair/pair].

Merci de bien vouloir nous remonter toutes anomalies et alertes.
Bien cordialement,',1,'2026-07-05 21:06:42.682344','2026-07-05 21:06:42.682350');
CREATE TABLE scenario (
	id INTEGER NOT NULL, 
	code VARCHAR, 
	nom VARCHAR NOT NULL, 
	description TEXT, 
	type_dso_principal VARCHAR, 
	actif BOOLEAN, 
	created_at DATETIME, 
	created_by VARCHAR, 
	updated_at DATETIME, 
	updated_by VARCHAR, 
	PRIMARY KEY (id), 
	UNIQUE (code)
);
INSERT INTO "scenario" VALUES(1,'SCEN_CREATION_SERVICE','Création de service','Création de service IPTV / MULT / CONV','CREATION_SERVICE_IPTV',1,'2026-03-03 11:43:59.742349',NULL,'2026-03-03 11:43:59.742353',NULL);
INSERT INTO "scenario" VALUES(2,'SCEN_ARRET_SERVICE','Arrêt de service','Arrêt de service(s) IPTV / MULT / CONV / distributeur tiers','ARRET_SERVICE',1,'2026-03-03 11:43:59.747817',NULL,'2026-03-03 11:43:59.747821',NULL);
INSERT INTO "scenario" VALUES(3,'SCEN_CHGT_CAPTATION','Changement de captation / migration','Migration de flux / changement de captation','CHANGEMENT_CAPTATION',1,'2026-03-03 11:43:59.751292',NULL,'2026-03-03 11:43:59.751295',NULL);
INSERT INTO "scenario" VALUES(4,'SCEN_RENOMMAGE','Renommage de service','Renommage de programmes / services','RENOMMAGE',1,'2026-03-03 11:43:59.761120',NULL,'2026-03-03 11:43:59.761124',NULL);
INSERT INTO "scenario" VALUES(5,'SCEN_MUTUALISATION','Mutualisation / distributeur tiers / autres clients','Mutualisation de flux, distributeur tiers, XCos','MUTUALISATION_FLUX',1,'2026-03-03 11:43:59.765563',NULL,'2026-03-03 11:43:59.765567',NULL);
INSERT INTO "scenario" VALUES(6,'SCEN_SCRAMBLING','Scrambling / Freescrambling / cryptage','Modifications de cryptage et freescrambling','SCRAMBLING',1,'2026-03-03 11:43:59.769143',NULL,'2026-03-03 11:43:59.769145',NULL);
INSERT INTO "scenario" VALUES(7,'SCEN_SERVICES_RETARDES','Services retardés (time-shift DROM)','Services retardés pour DROM','CREATION_SERVICE_IPTV',1,'2026-03-03 11:43:59.774128',NULL,'2026-03-03 11:43:59.774133',NULL);
CREATE TABLE scenario_ot (
	id INTEGER NOT NULL, 
	scenario_id INTEGER, 
	ot_id INTEGER, 
	ordre INTEGER NOT NULL, 
	obligatoire BOOLEAN, 
	commentaire TEXT, 
	created_at DATETIME, 
	created_by VARCHAR, 
	updated_at DATETIME, 
	updated_by VARCHAR, 
	PRIMARY KEY (id), 
	FOREIGN KEY(scenario_id) REFERENCES scenario (id) ON DELETE CASCADE, 
	FOREIGN KEY(ot_id) REFERENCES ot (id) ON DELETE CASCADE
);
INSERT INTO "scenario_ot" VALUES(1,1,2,1,1,'','2026-03-03 11:43:59.779819',NULL,'2026-03-03 11:43:59.779823',NULL);
INSERT INTO "scenario_ot" VALUES(2,1,1,2,1,'','2026-03-03 11:43:59.779824',NULL,'2026-03-03 11:43:59.779825',NULL);
INSERT INTO "scenario_ot" VALUES(3,1,3,3,1,'','2026-03-03 11:43:59.779826',NULL,'2026-03-03 11:43:59.779827',NULL);
INSERT INTO "scenario_ot" VALUES(4,1,4,4,1,'','2026-03-03 11:43:59.779828',NULL,'2026-03-03 11:43:59.779829',NULL);
INSERT INTO "scenario_ot" VALUES(5,1,6,5,1,'','2026-03-03 11:43:59.779829',NULL,'2026-03-03 11:43:59.779830',NULL);
INSERT INTO "scenario_ot" VALUES(6,1,10,6,1,'','2026-03-03 11:43:59.779831',NULL,'2026-03-03 11:43:59.779832',NULL);
INSERT INTO "scenario_ot" VALUES(7,1,23,7,1,'','2026-03-03 11:43:59.779833',NULL,'2026-03-03 11:43:59.779834',NULL);
INSERT INTO "scenario_ot" VALUES(8,1,22,8,1,'','2026-03-03 11:43:59.779835',NULL,'2026-03-03 11:43:59.779836',NULL);
INSERT INTO "scenario_ot" VALUES(9,1,38,9,1,'','2026-03-03 11:43:59.779837',NULL,'2026-03-03 11:43:59.779838',NULL);
INSERT INTO "scenario_ot" VALUES(10,1,39,10,1,'','2026-03-03 11:43:59.779839',NULL,'2026-03-03 11:43:59.779839',NULL);
INSERT INTO "scenario_ot" VALUES(11,1,40,11,1,'','2026-03-03 11:43:59.779840',NULL,'2026-03-03 11:43:59.779841',NULL);
INSERT INTO "scenario_ot" VALUES(12,2,9,1,1,'','2026-03-03 11:43:59.779842',NULL,'2026-03-03 11:43:59.779843',NULL);
INSERT INTO "scenario_ot" VALUES(13,2,15,2,1,'','2026-03-03 11:43:59.779844',NULL,'2026-03-03 11:43:59.779845',NULL);
INSERT INTO "scenario_ot" VALUES(14,2,34,3,1,'','2026-03-03 11:43:59.779846',NULL,'2026-03-03 11:43:59.779847',NULL);
INSERT INTO "scenario_ot" VALUES(15,2,12,4,1,'','2026-03-03 11:43:59.779847',NULL,'2026-03-03 11:43:59.779848',NULL);
INSERT INTO "scenario_ot" VALUES(16,2,13,5,1,'','2026-03-03 11:43:59.779849',NULL,'2026-03-03 11:43:59.779850',NULL);
INSERT INTO "scenario_ot" VALUES(17,2,11,6,1,'','2026-03-03 11:43:59.779851',NULL,'2026-03-03 11:43:59.779852',NULL);
INSERT INTO "scenario_ot" VALUES(18,2,33,7,1,'','2026-03-03 11:43:59.779853',NULL,'2026-03-03 11:43:59.779854',NULL);
INSERT INTO "scenario_ot" VALUES(19,2,16,8,1,'','2026-03-03 11:43:59.779855',NULL,'2026-03-03 11:43:59.779855',NULL);
INSERT INTO "scenario_ot" VALUES(20,2,18,9,1,'','2026-03-03 11:43:59.779856',NULL,'2026-03-03 11:43:59.779857',NULL);
INSERT INTO "scenario_ot" VALUES(21,2,14,10,1,'','2026-03-03 11:43:59.779858',NULL,'2026-03-03 11:43:59.779859',NULL);
INSERT INTO "scenario_ot" VALUES(22,2,35,11,1,'','2026-03-03 11:43:59.779860',NULL,'2026-03-03 11:43:59.779861',NULL);
INSERT INTO "scenario_ot" VALUES(23,2,19,12,1,'','2026-03-03 11:43:59.779862',NULL,'2026-03-03 11:43:59.779862',NULL);
INSERT INTO "scenario_ot" VALUES(24,3,2,1,1,'','2026-03-03 11:43:59.779863',NULL,'2026-03-03 11:43:59.779864',NULL);
INSERT INTO "scenario_ot" VALUES(25,3,1,2,1,'','2026-03-03 11:43:59.779865',NULL,'2026-03-03 11:43:59.779866',NULL);
INSERT INTO "scenario_ot" VALUES(26,3,26,3,1,'','2026-03-03 11:43:59.779867',NULL,'2026-03-03 11:43:59.779868',NULL);
INSERT INTO "scenario_ot" VALUES(27,3,3,4,1,'','2026-03-03 11:43:59.779869',NULL,'2026-03-03 11:43:59.779869',NULL);
INSERT INTO "scenario_ot" VALUES(28,3,5,5,1,'','2026-03-03 11:43:59.779870',NULL,'2026-03-03 11:43:59.779871',NULL);
INSERT INTO "scenario_ot" VALUES(29,3,7,6,1,'','2026-03-03 11:43:59.779872',NULL,'2026-03-03 11:43:59.779873',NULL);
INSERT INTO "scenario_ot" VALUES(30,3,8,7,1,'','2026-03-03 11:43:59.779874',NULL,'2026-03-03 11:43:59.779875',NULL);
INSERT INTO "scenario_ot" VALUES(31,3,15,8,1,'','2026-03-03 11:43:59.779876',NULL,'2026-03-03 11:43:59.779876',NULL);
INSERT INTO "scenario_ot" VALUES(32,3,11,9,1,'','2026-03-03 11:43:59.779877',NULL,'2026-03-03 11:43:59.779878',NULL);
INSERT INTO "scenario_ot" VALUES(33,3,16,10,1,'','2026-03-03 11:43:59.779879',NULL,'2026-03-03 11:43:59.779880',NULL);
INSERT INTO "scenario_ot" VALUES(34,3,17,11,1,'','2026-03-03 11:43:59.779881',NULL,'2026-03-03 11:43:59.779882',NULL);
INSERT INTO "scenario_ot" VALUES(35,3,14,12,1,'','2026-03-03 11:43:59.779883',NULL,'2026-03-03 11:43:59.779883',NULL);
INSERT INTO "scenario_ot" VALUES(36,3,27,13,1,'','2026-03-03 11:43:59.779884',NULL,'2026-03-03 11:43:59.779885',NULL);
INSERT INTO "scenario_ot" VALUES(37,3,28,14,1,'','2026-03-03 11:43:59.779886',NULL,'2026-03-03 11:43:59.779887',NULL);
INSERT INTO "scenario_ot" VALUES(38,3,29,15,1,'','2026-03-03 11:43:59.779888',NULL,'2026-03-03 11:43:59.779889',NULL);
INSERT INTO "scenario_ot" VALUES(39,3,30,16,1,'','2026-03-03 11:43:59.779890',NULL,'2026-03-03 11:43:59.779891',NULL);
INSERT INTO "scenario_ot" VALUES(40,3,32,17,1,'','2026-03-03 11:43:59.779891',NULL,'2026-03-03 11:43:59.779892',NULL);
INSERT INTO "scenario_ot" VALUES(41,3,31,18,1,'','2026-03-03 11:43:59.779893',NULL,'2026-03-03 11:43:59.779894',NULL);
INSERT INTO "scenario_ot" VALUES(42,3,36,19,1,'','2026-03-03 11:43:59.779895',NULL,'2026-03-03 11:43:59.779896',NULL);
INSERT INTO "scenario_ot" VALUES(43,4,25,1,1,'','2026-03-03 11:43:59.779897',NULL,'2026-03-03 11:43:59.779898',NULL);
INSERT INTO "scenario_ot" VALUES(44,4,24,2,1,'','2026-03-03 11:43:59.779898',NULL,'2026-03-03 12:31:31.361612',NULL);
INSERT INTO "scenario_ot" VALUES(45,4,40,3,1,'','2026-03-03 11:43:59.779900',NULL,'2026-03-03 12:31:31.361616',NULL);
INSERT INTO "scenario_ot" VALUES(46,5,20,1,1,'','2026-03-03 11:43:59.779902',NULL,'2026-03-03 11:43:59.779903',NULL);
INSERT INTO "scenario_ot" VALUES(47,5,21,2,1,'','2026-03-03 11:43:59.779904',NULL,'2026-03-03 11:43:59.779904',NULL);
INSERT INTO "scenario_ot" VALUES(48,5,26,3,1,'','2026-03-03 11:43:59.779905',NULL,'2026-03-03 11:43:59.779906',NULL);
INSERT INTO "scenario_ot" VALUES(49,5,34,4,1,'','2026-03-03 11:43:59.779907',NULL,'2026-03-03 11:43:59.779908',NULL);
INSERT INTO "scenario_ot" VALUES(50,5,33,5,1,'','2026-03-03 11:43:59.779909',NULL,'2026-03-03 11:43:59.779910',NULL);
INSERT INTO "scenario_ot" VALUES(51,6,37,1,1,'','2026-03-03 11:43:59.779911',NULL,'2026-03-03 11:43:59.779912',NULL);
INSERT INTO "scenario_ot" VALUES(52,6,41,2,1,'','2026-03-03 11:43:59.779913',NULL,'2026-03-03 11:43:59.779914',NULL);
INSERT INTO "scenario_ot" VALUES(53,6,42,3,1,'','2026-03-03 11:43:59.779915',NULL,'2026-03-03 11:43:59.779915',NULL);
INSERT INTO "scenario_ot" VALUES(54,6,43,4,1,'','2026-03-03 11:43:59.779916',NULL,'2026-03-03 11:43:59.779917',NULL);
INSERT INTO "scenario_ot" VALUES(55,6,44,5,1,'','2026-03-03 11:43:59.779918',NULL,'2026-03-03 11:43:59.779919',NULL);
INSERT INTO "scenario_ot" VALUES(56,7,38,1,1,'','2026-03-03 11:43:59.779920',NULL,'2026-03-03 11:43:59.779921',NULL);
INSERT INTO "scenario_ot" VALUES(57,7,39,2,1,'','2026-03-03 11:43:59.779922',NULL,'2026-03-03 11:43:59.779923',NULL);
CREATE TABLE sous_cas (
	id INTEGER NOT NULL, 
	cas_id INTEGER NOT NULL, 
	code VARCHAR NOT NULL, 
	sous_type_code VARCHAR, 
	nom VARCHAR NOT NULL, 
	description TEXT, 
	ordre INTEGER, 
	actif BOOLEAN, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(cas_id) REFERENCES cas (id) ON DELETE CASCADE
);
INSERT INTO "sous_cas" VALUES(1,1,'K1.1','SAT_TO_SAT','Satellite -> Satellite','Migration d''un satellite vers un autre satellite.',1,1,'2026-05-05 08:38:13.800090','2026-05-05 08:38:13.800092');
INSERT INTO "sous_cas" VALUES(2,1,'K1.2','SAT_TO_GCXN','Satellite -> GCxN','Migration depuis un satellite vers le réseau interne Globecast (GCxN).',2,1,'2026-05-05 08:38:13.800094','2026-05-05 08:38:13.800095');
INSERT INTO "sous_cas" VALUES(3,1,'K1.3','SAT_TO_IP','Satellite -> IP','Migration depuis un satellite vers un flux IP Internet.',3,1,'2026-05-05 08:38:13.800096','2026-05-05 08:38:13.800097');
INSERT INTO "sous_cas" VALUES(4,1,'K1.4','GCXN_TO_IP','GCxN -> IP','Migration depuis le réseau interne GCxN vers un flux IP Internet.',4,1,'2026-05-05 08:38:13.800098','2026-05-05 08:38:13.800099');
INSERT INTO "sous_cas" VALUES(5,1,'K1.5','IP_TO_IP','IP -> IP','Changement de fournisseur IP.',5,1,'2026-05-05 08:38:13.800100','2026-05-05 08:38:13.800101');
INSERT INTO "sous_cas" VALUES(6,2,'K2.1','Création simple mire IPTV','Création simple mire IPTV',NULL,1,1,'2026-07-15 13:11:32.218209','2026-07-15 13:11:32.218213');
INSERT INTO "sous_cas" VALUES(7,4,'STOP_TOTAL','STOP_TOTAL','Arret total du service',NULL,1,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(8,4,'STOP_IPTV','STOP_IPTV','Arret de la diffusion IPTV',NULL,2,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(9,4,'STOP_OTT','STOP_OTT','Arret de la diffusion OTT',NULL,3,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(10,5,'STOP_ACQ_SAT','STOP_ACQ_SAT','Arret acquisition satellite',NULL,1,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(11,5,'STOP_ACQ_IP','STOP_ACQ_IP','Arret acquisition IP',NULL,2,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(12,5,'STOP_ACQ_GCXN','STOP_ACQ_GCXN','Arret acquisition GCxN',NULL,3,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(13,6,'RENAME_SERVICE','RENAME_SERVICE','Renommage du service',NULL,1,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(14,6,'RENAME_PROGRAMME','RENAME_PROGRAMME','Renommage du programme',NULL,2,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(15,6,'RENAME_LES_DEUX','RENAME_LES_DEUX','Renommage service et programme',NULL,3,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(16,2,'ACQ_SAT','ACQ_SAT','Creation avec acquisition satellite',NULL,2,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(17,2,'ACQ_IP','ACQ_IP','Creation avec acquisition IP',NULL,3,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(18,2,'ACQ_GCXN','ACQ_GCXN','Creation avec acquisition GCxN',NULL,4,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(19,3,'REUSE_G','REUSE_G','Reutilisation d''un flux existant',NULL,1,1,NULL,NULL);
INSERT INTO "sous_cas" VALUES(20,3,'SANS_REUSE','SANS_REUSE','Creation sans reutilisation',NULL,2,1,NULL,NULL);
CREATE TABLE sous_cas_ot (
	id INTEGER NOT NULL, 
	sous_cas_id INTEGER NOT NULL, 
	ot_id INTEGER NOT NULL, 
	ordre INTEGER NOT NULL, 
	obligatoire BOOLEAN, 
	commentaire TEXT, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(sous_cas_id) REFERENCES sous_cas (id) ON DELETE CASCADE, 
	FOREIGN KEY(ot_id) REFERENCES ot (id) ON DELETE CASCADE
);
INSERT INTO "sous_cas_ot" VALUES(1,2,1,1,1,NULL,'2026-07-05 21:06:42.657739','2026-07-05 21:06:42.657746');
INSERT INTO "sous_cas_ot" VALUES(2,2,2,2,1,NULL,'2026-07-05 21:06:42.659190','2026-07-05 21:06:42.659194');
INSERT INTO "sous_cas_ot" VALUES(3,2,3,3,1,NULL,'2026-07-05 21:06:42.660126','2026-07-05 21:06:42.660130');
INSERT INTO "sous_cas_ot" VALUES(4,2,4,4,1,NULL,'2026-07-05 21:06:42.662124','2026-07-05 21:06:42.662129');
INSERT INTO "sous_cas_ot" VALUES(5,1,4,4,1,NULL,'2026-07-05 21:06:42.662133','2026-07-05 21:06:42.662136');
INSERT INTO "sous_cas_ot" VALUES(6,3,4,5,1,NULL,'2026-07-05 21:06:42.662139','2026-07-05 21:06:42.662143');
INSERT INTO "sous_cas_ot" VALUES(7,4,4,5,1,NULL,'2026-07-05 21:06:42.662146','2026-07-05 21:06:42.662149');
INSERT INTO "sous_cas_ot" VALUES(8,5,4,4,1,NULL,'2026-07-05 21:06:42.662152','2026-07-05 21:06:42.662155');
INSERT INTO "sous_cas_ot" VALUES(9,2,5,5,1,NULL,'2026-07-05 21:06:42.663694','2026-07-05 21:06:42.663698');
INSERT INTO "sous_cas_ot" VALUES(10,2,6,6,1,NULL,'2026-07-05 21:06:42.664782','2026-07-05 21:06:42.664787');
INSERT INTO "sous_cas_ot" VALUES(11,1,6,7,1,NULL,'2026-07-05 21:06:42.664790','2026-07-05 21:06:42.664793');
INSERT INTO "sous_cas_ot" VALUES(12,3,6,8,1,NULL,'2026-07-05 21:06:42.664801','2026-07-05 21:06:42.664804');
INSERT INTO "sous_cas_ot" VALUES(13,2,7,7,1,NULL,'2026-07-05 21:06:42.666293','2026-07-05 21:06:42.666297');
INSERT INTO "sous_cas_ot" VALUES(14,1,7,6,1,NULL,'2026-07-05 21:06:42.666301','2026-07-05 21:06:42.666304');
INSERT INTO "sous_cas_ot" VALUES(15,3,7,7,1,NULL,'2026-07-05 21:06:42.666308','2026-07-05 21:06:42.666311');
INSERT INTO "sous_cas_ot" VALUES(16,4,7,7,1,NULL,'2026-07-05 21:06:42.666314','2026-07-05 21:06:42.666317');
INSERT INTO "sous_cas_ot" VALUES(17,5,7,6,1,NULL,'2026-07-05 21:06:42.666321','2026-07-05 21:06:42.666324');
INSERT INTO "sous_cas_ot" VALUES(18,2,8,8,1,NULL,'2026-07-05 21:06:42.667761','2026-07-05 21:06:42.667765');
INSERT INTO "sous_cas_ot" VALUES(19,1,8,5,1,NULL,'2026-07-05 21:06:42.667768','2026-07-05 21:06:42.667776');
INSERT INTO "sous_cas_ot" VALUES(20,3,8,6,1,NULL,'2026-07-05 21:06:42.667779','2026-07-05 21:06:42.667782');
INSERT INTO "sous_cas_ot" VALUES(21,4,8,6,1,NULL,'2026-07-05 21:06:42.667786','2026-07-05 21:06:42.667789');
INSERT INTO "sous_cas_ot" VALUES(22,2,9,9,1,NULL,'2026-07-05 21:06:42.669265','2026-07-05 21:06:42.669269');
INSERT INTO "sous_cas_ot" VALUES(23,1,9,8,1,NULL,'2026-07-05 21:06:42.669273','2026-07-05 21:06:42.669277');
INSERT INTO "sous_cas_ot" VALUES(24,3,9,9,1,NULL,'2026-07-05 21:06:42.669280','2026-07-05 21:06:42.669284');
INSERT INTO "sous_cas_ot" VALUES(25,4,9,9,1,NULL,'2026-07-05 21:06:42.669292','2026-07-05 21:06:42.669295');
INSERT INTO "sous_cas_ot" VALUES(26,5,9,8,1,NULL,'2026-07-05 21:06:42.669300','2026-07-05 21:06:42.669305');
INSERT INTO "sous_cas_ot" VALUES(27,1,10,1,1,NULL,'2026-07-05 21:06:42.670893','2026-07-05 21:06:42.670899');
INSERT INTO "sous_cas_ot" VALUES(28,1,11,2,1,NULL,'2026-07-05 21:06:42.672517','2026-07-05 21:06:42.672523');
INSERT INTO "sous_cas_ot" VALUES(29,3,11,3,1,NULL,'2026-07-05 21:06:42.672528','2026-07-05 21:06:42.672533');
INSERT INTO "sous_cas_ot" VALUES(30,4,11,3,1,NULL,'2026-07-05 21:06:42.672538','2026-07-05 21:06:42.672542');
INSERT INTO "sous_cas_ot" VALUES(31,5,11,3,1,NULL,'2026-07-05 21:06:42.672547','2026-07-05 21:06:42.672551');
INSERT INTO "sous_cas_ot" VALUES(32,1,12,3,1,NULL,'2026-07-05 21:06:42.674075','2026-07-05 21:06:42.674082');
INSERT INTO "sous_cas_ot" VALUES(33,3,13,1,1,NULL,'2026-07-05 21:06:42.675551','2026-07-05 21:06:42.675558');
INSERT INTO "sous_cas_ot" VALUES(34,4,13,1,1,NULL,'2026-07-05 21:06:42.675563','2026-07-05 21:06:42.675567');
INSERT INTO "sous_cas_ot" VALUES(35,5,13,1,1,NULL,'2026-07-05 21:06:42.675572','2026-07-05 21:06:42.675576');
INSERT INTO "sous_cas_ot" VALUES(36,3,14,2,1,NULL,'2026-07-05 21:06:42.677477','2026-07-05 21:06:42.677483');
INSERT INTO "sous_cas_ot" VALUES(37,4,14,2,1,NULL,'2026-07-05 21:06:42.677489','2026-07-05 21:06:42.677493');
INSERT INTO "sous_cas_ot" VALUES(38,5,14,2,1,NULL,'2026-07-05 21:06:42.677498','2026-07-05 21:06:42.677503');
INSERT INTO "sous_cas_ot" VALUES(39,3,15,4,1,NULL,'2026-07-05 21:06:42.679056','2026-07-05 21:06:42.679062');
INSERT INTO "sous_cas_ot" VALUES(40,4,16,4,1,NULL,'2026-07-05 21:06:42.680295','2026-07-05 21:06:42.680304');
INSERT INTO "sous_cas_ot" VALUES(41,4,17,8,1,NULL,'2026-07-05 21:06:42.681487','2026-07-05 21:06:42.681493');
INSERT INTO "sous_cas_ot" VALUES(42,5,18,5,1,NULL,'2026-07-05 21:06:42.682630','2026-07-05 21:06:42.682636');
INSERT INTO "sous_cas_ot" VALUES(43,5,19,7,1,NULL,'2026-07-05 21:06:42.683306','2026-07-05 21:06:42.683313');
CREATE INDEX ix_scenario_id ON scenario (id);
CREATE INDEX ix_scenario_ot_id ON scenario_ot (id);
CREATE INDEX ix_ot_id ON ot (id);
CREATE INDEX ix_cas_id ON cas (id);
CREATE INDEX ix_sous_cas_id ON sous_cas (id);
CREATE INDEX ix_sous_cas_ot_id ON sous_cas_ot (id);
CREATE INDEX ix_logs_predictions_id ON logs_predictions (id);
CREATE INDEX ix_logs_predictions_cas_predit ON logs_predictions (cas_predit);
CREATE INDEX ix_logs_predictions_corrige_par_humain ON logs_predictions (corrige_par_humain);
CREATE INDEX ix_logs_predictions_horodatage ON logs_predictions (horodatage);
COMMIT;