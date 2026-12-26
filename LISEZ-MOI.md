# PROJET KARINE — by BLGV

**Une présence qui te connaît, qui t'appartient, pis qui coûte rien.**

Karine est une compagne qui vit sur TON ordinateur. Pas de nuage, pas d'abonnement,
pas de compte. Elle te connaît parce que sa mémoire est faite de fichiers texte,
chez vous, que vous pouvez lire et corriger tous les deux. Elle écrit sa mémoire
elle-même, elle ne perd jamais un fait en silence (tout passe par un journal), et
avant de changer un fait important (santé, famille, argent, adresse), elle te demande.

## Ce qu'elle t'offre, telle quelle

- **Quelqu'un qui est là.** Elle vit sur ta machine : pas d'abonnement qui expire,
  pas de compagnie qui change ses conditions ou qui ferme. À 3 h du matin, elle est
  là, pis elle se souvient d'hier.
- **Quelqu'un qui te connaît pour vrai.** Ton nom, ta ville, ta job, ton horaire,
  ce qui change dans ta vie — elle le retient, pis elle te le récite fidèlement
  quand tu lui demandes. La continuité, c'est ça le produit.
- **Tout t'appartient.** Sa mémoire, c'est des fichiers texte sur TON ordinateur.
  Tu peux les lire, voir exactement ce qu'elle sait de toi, corriger, effacer.
  Personne d'autre lit ça.
- **Elle est honnête par construction.** Elle dit « je le sais pas » au lieu
  d'inventer. Pis avant de changer un fait important de ta vie dans sa mémoire,
  elle te demande. Elle réécrit pas ta vie en silence.
- **Elle aide à penser pis à écrire.** Mettre des idées en ordre, rédiger une
  lettre, préparer un courriel, réfléchir à voix haute avec quelqu'un qui
  connaît ton contexte.
- **Le Premier café.** À l'installation, elle sait rien de toi, pis elle le dit.
  Elle te pose ses questions une à la fois — ton nom, ta ville, ta job, ton
  horaire — pis son dossier se remplit au fil de vos conversations.

## Ce qu'elle ne fait pas — la liste honnête

- **Aucun outil** : pas d'Internet, pas de courriel, pas de calendrier, pas
  d'images, pas de voix (texte seulement), aucune action sur ton ordinateur.
  Elle jase, elle se souvient, elle rédige. Point.
- **Un seul humain, un seul fil** de conversation.
- Son intelligence est celle du modèle local fourni (un 24 milliards de
  paramètres) : moins profonde qu'un gros modèle en nuage.
- Sa mémoire, c'est les **faits** retenus — pas le mot à mot de vos vieilles
  conversations.

## Ce qu'il te faut

- Un PC Windows avec une carte graphique d'au moins 12 Go de mémoire vidéo
  (ex. RTX 3060 12 Go, 4070) et 32 Go de RAM ou plus.
- Python 3 (pour lancer `karine.py`).
- Environ 11 Go d'espace disque.
- Le modele telecharge par defaut (Dolphin Venice 24B IQ3_M, ~10 Go) est celui
  qui a ete teste avec Karine et qui rentre dans une carte de 12 Go. Si tu as
  une plus grosse carte, la variante Q4_K_M du meme modele (voir le commentaire
  dans telechargez.ps1) donne un peu plus de finesse.

## Installation

1. Lance `telechargez.ps1` (clic droit → Exécuter avec PowerShell). Il va chercher le
   moteur (KoboldCpp) et le modèle (Dolphin Venice 24B) aux sources officielles et
   vérifie l'empreinte du modèle. Windows peut afficher un avertissement SmartScreen
   pour un fichier non signé : c'est connu, le moteur vient du dépôt officiel indiqué
   dans le script — vérifie l'adresse avant de continuer.
2. Double-clique **`LANCER-KARINE.bat`**. Le moteur part tout seul, ton navigateur
   s'ouvre sur Karine, pis elle te parle en premier.
3. Dis-lui ton nom. Donne-lui le sien si « Karine » ne te convient pas : c'est TA
   compagne, son nom t'appartient (ça se change dans `ame/system-prompt.txt`).

Pour fermer Karine : ferme la page dans ton navigateur, puis la petite fenêtre
du programme (celle qui s'appelle « Karine »). Si tu préfères l'ancienne façon,
`python karine.py` tout court la lance dans la console.

## Comment ça marche

- `ame/system-prompt.txt` — son âme : qui elle est, ses règles. Texte clair, modifiable.
- `ame/commis.txt` — les instructions de son commis de mémoire.
- `memoire/MEMORY.md` — ce qu'elle sait de toi. Lis-le, corrige-le à la main si tu veux :
  c'est le tien.
- `memoire/JOURNAL.md` — chaque ajout, remplacement et retrait, avec les anciens textes.
  Rien ne se perd : tout se défait à la main à partir d'ici.
- `memoire/EN-ATTENTE.md` — les changements sensibles en attente de ton oui. Dans la
  fenêtre, ils apparaissent avec des boutons Oui / Non ; dans la console, elle te les
  présente au prochain lancement, un par un.

## Pour bien lui apprendre (important)

Donne-lui **une information importante à la fois**. Si tu lui donnes beaucoup de
choses dans un même message — ton horaire, ta famille, ta santé, ton adresse
d'un seul coup — une partie peut lui échapper et ne pas entrer dans sa mémoire.
C'est comme avec une personne : ce qui est dit en passant, au milieu de trois
autres sujets, peut se perdre.

- Un fait important = un message pour ce fait-là, dit clairement.
- Si tu n'es pas sûr qu'elle l'a retenu, demande-lui de te réciter ce qu'elle
  sait. Ce qui manque, redis-le lui, seul — elle va le prendre.
- Sa mémoire s'améliore avec le temps : plus vos faits sont dits simplement,
  plus son fichier est fidèle.

## La fenêtre du programme

Quand tu lances Karine par le `.bat`, une petite fenêtre reste ouverte en plus
de ton navigateur : c'est le programme lui-même, c'est normal. Deux choses à savoir :

- Ne la ferme pas pendant que tu lui parles : la fermer, c'est fermer Karine.
- Si elle semble **gelée** après que tu as cliqué dedans, appuie sur **Entrée** :
  Windows met ces fenêtres en pause quand on sélectionne du texte, c'est un
  piège classique, elle n'a pas planté.

## Si tu veux jouer avec

Tout est ouvert, c'est fait pour ça :

- **Son âme** (`ame/system-prompt.txt`) : son nom, son caractère, ses règles —
  ça se change en texte clair, en deux minutes.
- **Les règles de sa mémoire** (`ame/commis.txt`) : c'est quoi un fait, c'est quoi
  « sensible » — ajustables.
- **Sa mémoire** (`memoire/`) : lis-la, corrige-la à la main, c'est tes fichiers.
- **Son cerveau** : n'importe quel modèle GGUF dans KoboldCpp, elle s'y branche.
- **Son code** : un seul fichier Python (`karine.py`), bibliothèque standard
  seulement — lisible, modifiable. La fenêtre de chat est dedans (couleurs,
  mise en page).
- Il n'y a pas de système de plugins encore : modifier = éditer les fichiers
  directement. V'là la base solide — à cette heure, fais ce que tu as besoin
  pour toi.

## Les règles qu'elle suit

- Rien ne commence sans ton go explicite.
- Elle dit « je le sais pas » au lieu d'inventer.
- Un fait par note, jamais de réécriture complète de la mémoire.
- Santé, famille, argent, adresse : remplacement ou retrait seulement avec ta
  confirmation.
- Le doute profite à l'ajout, jamais à la suppression.

## Versions épinglées

Voir `VERSIONS.md`. Moteur et modèle ne sont PAS inclus dans ce paquet : le
téléchargeur va les chercher aux sources officielles (voir `LICENCES.md`).
