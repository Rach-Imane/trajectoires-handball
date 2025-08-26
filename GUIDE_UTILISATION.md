# Guide d'Utilisation Rapide - Trajectoires-Handball

## 🚀 Démarrage Rapide

### Option 1 : Double-clic sur le fichier batch
1. Double-cliquez sur `run_project.bat`
2. Le script installera automatiquement les dépendances
3. Le projet se lancera et affichera les graphiques

### Option 2 : Via la ligne de commande
```bash
# Installation des dépendances
pip install -r requirements.txt

# Test et exécution
python test_run.py

# Ou exécution directe
python main.py
```

## 📸 Comment Prendre des Captures d'Écran

### Méthode 1 : Sauvegarde directe depuis matplotlib
1. Quand un graphique s'affiche, appuyez sur **Ctrl+S**
2. Choisissez l'emplacement et le format (PNG recommandé)
3. Fermez la fenêtre avec **q**

### Méthode 2 : Capture d'écran Windows
1. Appuyez sur **Win+Shift+S**
2. Sélectionnez la zone du graphique
3. L'image sera copiée dans le presse-papiers
4. Collez-la dans Paint ou un autre éditeur d'image

### Méthode 3 : Outil de capture Windows
1. Tapez "Capture d'écran" dans le menu Démarrer
2. Cliquez sur "Nouveau"
3. Sélectionnez la fenêtre du graphique
4. Sauvegardez l'image

## 🔧 Résolution des Problèmes

### Erreur "Module not found"
```bash
pip install -r requirements.txt
```

### Graphiques qui ne s'affichent pas
- Vérifiez que Python est installé
- Assurez-vous que matplotlib est installé : `pip install matplotlib`
- Sur Windows, essayez : `pip install tkinter`

### Erreur de données
- Vérifiez que les fichiers JSON sont présents dans `data_handball/`
- Assurez-vous que les images de terrain sont disponibles

## 📁 Structure du Projet

```
Sport/
├── main.py              # Programme principal
├── voronoi.py           # Module d'analyse Voronoi
├── trajectoires.py      # Module d'analyse des trajectoires
├── test_run.py          # Script de test
├── run_project.bat      # Script Windows
├── requirements.txt     # Dépendances Python
├── data_handball/       # Données et images
│   ├── *.json          # Données des matchs
│   └── *.png           # Images de terrain
└── README.md            # Documentation principale
```

## 🎯 Fonctionnalités Principales

- **Analyse des positions** : Suivi des joueurs et de la balle
- **Diagrammes de Voronoi** : Visualisation des zones d'influence
- **Calculs de vitesse** : Analyse des mouvements des joueurs
- **Trajectoires** : Visualisation des déplacements sur le terrain

## 💡 Conseils d'Utilisation

1. **Navigation entre fenêtres** : Utilisez Alt+Tab pour passer d'une fenêtre à l'autre
2. **Fermeture des graphiques** : Appuyez sur 'q' dans chaque fenêtre matplotlib
3. **Sauvegarde** : Sauvegardez vos captures avant de fermer les fenêtres
4. **Données** : Vous pouvez modifier le fichier de données dans `main.py` pour analyser d'autres matchs

## 🆘 Support

Si vous rencontrez des problèmes :
1. Vérifiez que Python 3.7+ est installé
2. Assurez-vous que toutes les dépendances sont installées
3. Consultez le README.md pour plus de détails
4. Vérifiez que les fichiers de données sont présents
