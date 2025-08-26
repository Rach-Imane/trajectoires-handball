# Trajectoires-Handball

Ce projet analyse les trajectoires et déplacements des joueurs de handball à partir de données de match. Il génère des visualisations incluant des diagrammes de Voronoi, des trajectoires de joueurs et des analyses de zones.

## Fonctionnalités

- Analyse des positions des joueurs et de la balle
- Calcul des vitesses et accélérations
- Génération de diagrammes de Voronoi
- Visualisation des trajectoires sur le terrain
- Analyse des déplacements entre zones
- Support pour différents matchs de handball

## Installation

1. Clonez le dépôt :
```bash
git clone <votre-repo-url>
cd trajectoires-handball
```

2. Installez les dépendances :
```bash
pip install -r requirements.txt
```

## Utilisation

### Exécution du programme principal

```bash
python main.py
```

Le programme principal utilise le fichier de données par défaut : `data_handball/15_01_22_Algeria_Mens_Handball_v_France_Mens_Handball.json`

### Utilisation des modules individuels

```python
import voronoi as vo
import trajectoires as tj

# Charger des données
data = vo.load_data('chemin/vers/votre/fichier.json')

# Analyser les positions
points, ball, joueurs = vo.positions_joueurs(data)

# Calculer vitesses et accélérations
vitesses, accelerations = vo.calcul_vitesse_acceleration(points)

# Générer le diagramme de Voronoi
vo.voronoi(points, ball, joueurs, 'chemin/vers/image.png', vitesses, accelerations)
```

## Structure des données

Le projet utilise des fichiers JSON contenant les données de match avec :
- Positions des joueurs à différents moments
- Position de la balle
- Timestamps des événements

## Capture d'écran

Pour récupérer des captures d'écran des visualisations :

1. Exécutez le programme principal
2. Les graphiques s'afficheront dans des fenêtres matplotlib
3. Utilisez les outils de capture d'écran de votre système ou les fonctionnalités de matplotlib pour sauvegarder

## Dépendances

- numpy : Calculs numériques
- matplotlib : Visualisation et graphiques
- pandas : Manipulation des données
- scipy : Algorithmes scientifiques (Voronoi, Delaunay)

## Auteur

Projet développé pour l'analyse de données sportives.

## Licence

Ce projet est sous licence libre.
