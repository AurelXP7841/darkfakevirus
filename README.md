# darkfakevirus

Un **faux** virus pour faire une blague à un proche. Il ne lit, n'envoie, ne modifie et n'installe rien. La localisation et la distance sont inventées.

## Lancer (Windows)

**Avec l'exe** : onglet **Actions** du dépôt, dernière exécution de « Construire l'exe », télécharger l'archive `darkfakevirus-windows`, la décompresser et lancer `darkfakevirus.exe`. Python n'est pas nécessaire.

**Avec Python** :

1. Installer [Python 3](https://www.python.org/downloads/) (tkinter est inclus).
2. Double-cliquer sur `prank.pyw`.
3. Répondre **Oui**, puis s'éloigner du PC (8 secondes avant que le piège soit armé).

## Déroulé

1. Écran noir en attente.
2. La personne touche la souris ou le clavier : sang, musique, curseur qui tremble, popup et compteur (45 s).
3. Ballons, musique joyeuse et bouton **Arrêter le prank**.

## Arrêter avant la fin

- **Gestionnaire des tâches** (Ctrl+Maj+Échap) : mettre fin au processus Python qui affiche le prank. La popup « pas allé au bout » apparaît. Si tous les processus Python sont arrêtés d'un coup, elle n'apparaît pas.
- **Secours** : maintenir Échap 2 secondes (ferme sans popup).

## Avant de piéger quelqu'un

- Pas sur une personne anxieuse, cardiaque ou épileptique, ni sur un PC de travail.
- Rester à côté, et baisser le volume si elle porte un casque.

## Limites

- Seul l'écran principal est couvert.
- Réglages en haut de `prank.pyw` : durée, distance, volume.
