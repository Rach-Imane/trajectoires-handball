import numpy as np 
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os
import pandas as pd
from scipy.spatial import Voronoi
from matplotlib.collections import PolyCollection


import voronoi as vo


#definition des zones 
def zones():
    
    zones = {
        "milieu_6M": (-20, -14, -1.5, 1.5),
        "droite_6M": (-20, -14, 0, 6),
        "gauche_6M": (-20, -1.5, -6, 0),
        "milieu_9M": (-20, -11, -1.5, 1.5),
        "droite_9M": (6, 20, -6, 6),
        "gauche_9M": (-20, -6, -6, 6),
        "milieu_sup_9M": (-11, 11, -10, 10), 
        "droite_sup_9M": (9, 20, 10, 10),    
        "gauche_sup_9M": (-20, -9, 10, 10),
        }
    
    return zones 

def est_dans_quart_de_cercle(x, y, x_centre, y_centre, rayon):
    
    distance = np.sqrt((x - x_centre) ** 2 + (y - y_centre) ** 2)
    
    if distance <= rayon:
        if x_centre < 0: 
            return y < y_centre
        else:  
            return y > y_centre
    return False

#reurn la zone ou se trouve un joueur 
def zone_joueur(position):
    x,y = position
    for zone, (x_min , x_max , y_min , y_max) in zones().items():
        if zone == "droite_6M" :
            if est_dans_quart_de_cercle(x, y, -20, 1.5, 6): 
                return zone
        elif zone == "droite_9M" :
            if est_dans_quart_de_cercle(x, y, -20, 1.5, 9):  
                return zone
        elif zone == "gauche_6M":
            if est_dans_quart_de_cercle(x, y, -20, -1.5, 6):  
                return zone
        elif zone == "gauche_9M":
            if est_dans_quart_de_cercle(x, y, -20, -1.5, 9):  
                return zone
        else:
            if x_min <= x <= x_max and y_min <= y <= y_max :
                return zone
    return "hors zone"

###############################################################

#detection des changements de zones pour les joueurs 
def deplacements(joueurs , points):
        deplacements = {joueur: [] for joueur in joueurs.keys()}
        previous_positions = {}    
        
        for time,positions  in points.items():
            for joueur,position in positions.items():
                current_zone = zone_joueur(position)
                #print(f"{joueur} était à {time:.1f} secondes dans la zone {current_zone}")  # Affichage formaté
                if joueur in previous_positions:
                    previous_zone = previous_positions[joueur]
                    if previous_zone != current_zone:
                        deplacements[joueur].append((previous_zone,current_zone,time))
                previous_positions[joueur] = current_zone
                
        return deplacements
        

def afficher_deplacements_sur_terrain(deplacements, points, path,fig, ax, joueur_cible):
    dessiner_terrain_handball(path,fig,ax)
    descriptions = []

    couleurs = ['blue', 'green', 'red', 'orange', 'purple', 'brown', 'pink']
    couleur_index = 0
    for joueur, deplacements_joueur in deplacements.items():
        if joueur == joueur_cible: 
            for zone_A, zone_B, t_start in deplacements_joueur:
                #start_pos = points[t_start][joueur]
                coord_A = zones().get(zone_A)
                coord_B = zones().get(zone_B)

                if coord_A and coord_B:
                    center_A = [(coord_A[0] + coord_A[1]) / 2, (coord_A[2] + coord_A[3]) / 2]
                    center_B = [(coord_B[0] + coord_B[1]) / 2, (coord_B[2] + coord_B[3]) / 2]

                    couleur_fleche = couleurs[couleur_index % len(couleurs)]
                    ax.annotate('', xy=center_B, xytext=center_A,
                                arrowprops=dict(facecolor=couleur_fleche, edgecolor=couleur_fleche, 
                                                arrowstyle='-|>', lw=2, alpha=0.8))
                    
                    descriptions.append((couleur_fleche, f"{zone_A} → {zone_B} (t={t_start}s)"))
                    couleur_index += 1

    ax.legend(handles=[plt.Line2D([0], [0], color=couleur, lw=2, label=desc)
                       for couleur, desc in descriptions], 
              loc='upper left', bbox_to_anchor=(1, 1), title=f"Déplacements de {joueur_cible}")
    
    ax.set_title(f"Déplacements de {joueur_cible}", fontsize=14)
    
    plt.show()    
  
           
# classification des mouvements 
def classifier_trajectoires(deplacements , points , ball_positions , vitesse_seuil=1.5, angle_seuil=30 ):
    trajectoires = {joueur: [] for joueur in deplacements.keys()}

    for joueur, trajets in deplacements.items():
        for i in range(len(trajets) - 1):
            zone_A, zone_B, t_start = trajets[i]
            _, _, t_end = trajets[i + 1]

            coord_A = zones().get(zone_A) 
            coord_B = zones().get(zone_B)

            if coord_A is None or coord_B is None:
                continue  

            position_start = points[t_start][joueur]
            position_end = points[t_end][joueur]

            center_A = [(coord_A[0] + coord_A[1]) / 2, (coord_A[2] + coord_A[3]) / 2]
            center_B = [(coord_B[0] + coord_B[1]) / 2, (coord_B[2] + coord_B[3]) / 2]

            distance = np.linalg.norm(np.array(center_B) - np.array(center_A))
            delta_temps = t_end - t_start
            vitesse = distance / delta_temps if delta_temps > 0 else 0

            if vitesse > vitesse_seuil:
                trajectoires[joueur].append(("Course", zone_A, zone_B, t_start , t_end))

            
            # Calcul de la direction et détection de changement brusque (feinte)
            if i > 0:
                prev_position = points[trajets[i - 1][2]][joueur]
                vec1 = np.array(position_start) - np.array(prev_position)
                vec2 = np.array(position_end) - np.array(position_start)

                # Calcul de l'angle 
                angle = np.arccos(
                    np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
                ) * 180 / np.pi

                if angle > angle_seuil:
                    trajectoires[joueur].append(("Feinte",zone_A, zone_B, t_start , t_end))
           
            # Identifier Appel de balle, Croisé, Fixation
            if joueur in ball_positions.get(t_start, {}):
                for other_joueur, position_other in points[t_start].items():
                    if other_joueur != joueur:
                        distance_other = np.linalg.norm(
                            np.array(position_start) - np.array(position_other)
                        )
                        if distance_other < 2:  
                            if other_joueur in ball_positions.get(t_start, {}):
                                trajectoires[joueur].append(("Appel de Balle", zone_A, zone_B, t_start , t_end))
                            elif other_joueur in ball_positions.get(t_end, {}):
                                trajectoires[joueur].append(("Fixation", zone_A, zone_B, t_start , t_end))
            
            # Détection de croisements
            for other_joueur, other_trajets in trajectoires.items():
                if other_joueur != joueur:
                    for traj,zone_A2, zone_B2, t_start2,t_end2 in other_trajets:
                        if zone_A != zone_A2 and zone_B == zone_B2 and abs(t_start - t_start2) < 1:
                            trajectoires[joueur].append(("Croisé", zone_A, zone_B, t_start , t_end))

    return trajectoires


def afficher_trajectoires(trajectoires, points, path):
    fig, ax = plt.subplots(figsize=(10, 10))
    vo.afficher_terrain(path, fig, ax)  

    couleurs_actions = {
        "Course": "blue",
        "Feinte": "red",
        "Appel de Balle": "green",
        "Croisé": "orange",
        "Fixation": "purple"
    }

    for joueur, actions in trajectoires.items():
        for action, zone_A, zone_B, t_start, t_end in actions:
            coord_A = zones().get(zone_A)
            coord_B = zones().get(zone_B)

            if coord_A and coord_B:
                center_A = [(coord_A[0] + coord_A[1]) / 2, (coord_A[2] + coord_A[3]) / 2]
                center_B = [(coord_B[0] + coord_B[1]) / 2, (coord_B[2] + coord_B[3]) / 2]

                ax.annotate('', xy=center_B, xytext=center_A,
                            arrowprops=dict(facecolor=couleurs_actions[action],
                                            edgecolor=couleurs_actions[action],
                                            arrowstyle='-|>', lw=2, alpha=0.7))
                
   
    handles = [plt.Line2D([0], [0], color=couleur, lw=2, label=action)
               for action, couleur in couleurs_actions.items()]
    ax.legend(handles=handles, loc='upper left', bbox_to_anchor=(1, 1), title="Types d'actions")

    ax.set_title("Trajectoires des joueurs classifiées", fontsize=14)
    plt.show()
 
def dessiner_terrain_handball(path,fig,ax):
    
    largeur_terrain = 40  
    hauteur_terrain = 20  
    rayon_6m = 6
    rayon_9m = 9
    largeur_but = 3
    hauteur_but = 2

    hauteur_but_bas = -largeur_but / 2  
    hauteur_but_haut = largeur_but / 2

    ax.set_xlim(-20.5, 20.5)
    ax.set_ylim(-10.5, 10.5)

    terrain = patches.Rectangle((-20, -10), 40, 20, linewidth=2, edgecolor='black', facecolor='none')
    ax.add_patch(terrain)

    ax.plot([-20, -20], [hauteur_but_bas, hauteur_but_haut], color="black", linewidth=2)  
    ax.plot([20, 20], [hauteur_but_bas, hauteur_but_haut], color="black", linewidth=2) 

    arcs = [
        patches.Arc((-20, 0), 2 * rayon_6m, (2* rayon_6m) + largeur_but, angle=0, theta1=-90, theta2=90, color="blue", linewidth=2),
        patches.Arc((-20, 0), 2 * rayon_9m,(2* rayon_9m) + largeur_but, angle=0, theta1=-90, theta2=90, color="red", linewidth=1, linestyle="dashed"),
        patches.Arc((20, 0), 2 * rayon_6m, (2* rayon_6m) + largeur_but, angle=0, theta1=90, theta2=270, color="blue", linewidth=2),
        patches.Arc((20, 0), 2 * rayon_9m,(2* rayon_9m) + largeur_but, angle=0, theta1=90, theta2=270, color="red", linewidth=1, linestyle="dashed"),
    ]
    for arc in arcs:
        ax.add_patch(arc)

    ax.plot([0, 0], [-10, 10], color="black", linewidth=1)

    cages = [
        patches.Rectangle((-20, -1.5), 0.5, 3, linewidth=2, edgecolor='green', facecolor='none'),
        patches.Rectangle((19.5, -1.5), 0.5, 3, linewidth=2, edgecolor='green', facecolor='none'),
    ]
    for cage in cages:
        ax.add_patch(cage)

    ax.set_aspect('equal')

    return ax


# renvoie l equipe en attaque 
def equipe_en_possession(points , ball_positions , time ,players_info):
    
    if time not in ball_positions:
        return None  
    
    ball_position = ball_positions[time]
    
    distances = {}
    
    for joueur,position in points[time].items():
                distance = np.linalg.norm(np.array(position) - np.array(ball_position))
                distances[joueur] = distance
    
    if not distances:
        return None 
    
    joueur_proche = min(distances, key=distances.get)
    equipe = players_info.get(joueur_proche, {}).get("team", None)

    return equipe 
  
#zones de voronoi pour attaquants et defenseurs       
def calcul_voronoi_par_equipe(attaquants_positions, defenseurs_positions):
    vor_attaquants = Voronoi(attaquants_positions)
    vor_defenseurs = Voronoi(defenseurs_positions)
    
    return vor_attaquants, vor_defenseurs


#assigner un att a un defenseur via les zones de voronoi
def assigner_responsabilites(defender_positions, attacker_positions, vor_attaquants):
    responsabilities = {}

    for defender in defender_positions:
        min_distance = float('inf')
        assigned_attacker = None

        for attacker in attacker_positions:
            distance = np.linalg.norm(np.array(defender) - np.array(attacker))
            if distance < min_distance:
                min_distance = distance
                assigned_attacker = tuple(attacker)
        
        responsabilities[tuple(defender)] = assigned_attacker
    
    print(responsabilities)
    return responsabilities


def afficher_voronoi(ax, vor_attaquants, vor_defenseurs, attaquants_positions, defenseurs_positions):
    
    for simplex in vor_attaquants.ridge_vertices:
        if -1 not in simplex:  
            points = vor_attaquants.vertices[simplex]
            ax.plot(points[:, 0], points[:, 1], color='red', lw=1)
    
    for simplex in vor_defenseurs.ridge_vertices:
        if -1 not in simplex:
            points = vor_defenseurs.vertices[simplex]
            ax.plot(points[:, 0], points[:, 1], color='blue', lw=1)  

    ax.scatter(attaquants_positions[:, 0], attaquants_positions[:, 1], c='red', label="Attaquants")
    ax.scatter(defenseurs_positions[:, 0], defenseurs_positions[:, 1], c='blue', label="Défenseurs")

    ax.legend()
    ax.set_title("Diagrammes de Voronoi pour les équipes")
    plt.show()

# define si c un bloc 
def is_block(defender, attacker, direction="internal"):

    if direction == "internal":
        return defender[0] < attacker[0] 
    elif direction == "external":
        return defender[1] < attacker[1]  
    
    return False

# detecte si c un ecran
def is_screen(defender, attacker, ball_position):
    defender = np.array(defender)
    attacker = np.array(attacker)
    ball_position = np.array(ball_position)

    distance_defender_ball = np.linalg.norm(defender - ball_position)
    distance_attacker_defender = np.linalg.norm(attacker - defender)

    if distance_defender_ball < 2 and distance_attacker_defender < 1.5:  
        return True
    
    return False


def analyser_trajectoires(points, ball_positions, players_info,path):
    blocks = []
    screens = []
    all_responsibilities = {}
    
    for time, player_positions in points.items():
        equipe_attaque = equipe_en_possession(points,ball_positions,time,players_info)

        defender_positions = []
        attacker_positions = []
        
        for player, position in player_positions.items():
            team = players_info.get(player, {}).get("team", "")
            if team == equipe_attaque:
                attacker_positions.append(position)
            else:
                defender_positions.append(position)
        if len(attacker_positions) < 2 or len(defender_positions) < 2:
            continue
        
        vor_attaquants, vor_defenseurs = calcul_voronoi_par_equipe(
            np.array(attacker_positions), np.array(defender_positions)
        )        
        responsabilities = assigner_responsabilites(defender_positions, attacker_positions, vor_attaquants)
        all_responsibilities[time] = responsabilities

        for defender in defender_positions:
            for attacker in attacker_positions:
                if is_block(defender, attacker, direction="internal"):
                    blocks.append((defender, attacker, "internal"))
                elif is_block(defender, attacker, direction="external"):
                    blocks.append((defender, attacker, "external"))
                
                ball_position = ball_positions.get(time, None)
                if ball_position and is_screen(defender, attacker, ball_position):
                    screens.append((time, defender, attacker))

        print(f"Temps {time}:")
        print(f"  Blocs détectés: {blocks}")
        print(f"  Écrans détectés: {screens}")
        
        fig, ax = plt.subplots(figsize=(10, 10))
        dessiner_terrain_handball(path,fig,ax)
        calcul_voronoi_par_equipe( np.array(attacker_positions), np.array(defender_positions))
        plt.title(f"Zones de Voronoi et blocs/écrans à t={time}")
        plt.show()
        
    return blocks, screens, all_responsibilities

def afficher_tout(points, ball_positions, players_info, path):
    """
    Cette fonction affiche toutes les informations sur le terrain : 
    - Les zones de déplacement des joueurs.
    - Les trajectoires classifiées des joueurs (Course, Feinte, etc.).
    - Les Voronoi des attaquants et des défenseurs.
    - Les blocs et écrans détectés.
    """
    # Création de la figure et de l'axe pour les visualisations
    fig, ax = plt.subplots(figsize=(12, 12))

    # Dessiner le terrain de handball
    dessiner_terrain_handball(path, fig, ax)

    # Afficher les déplacements des joueurs
    deplacements_joueurs = deplacements(players_info, points)
    for joueur, deplacements_joueur in deplacements_joueurs.items():
        afficher_deplacements_sur_terrain(deplacements_joueurs, points, path, fig, ax, joueur)

    # Classification des trajectoires et affichage
    trajectoires = classifier_trajectoires(deplacements_joueurs, points, ball_positions)
    afficher_trajectoires(trajectoires, points, path)

    # Calcul et affichage des Voronoi
    attaquants_positions = [pos for player, pos in points.items() if players_info.get(player, {}).get('team') == 'attaque']
    defenseurs_positions = [pos for player, pos in points.items() if players_info.get(player, {}).get('team') == 'defense']
    
    vor_attaquants, vor_defenseurs = calcul_voronoi_par_equipe(np.array(attaquants_positions), np.array(defenseurs_positions))
    afficher_voronoi(ax, vor_attaquants, vor_defenseurs, attaquants_positions, defenseurs_positions)

    # Analyser les trajectoires pour détecter les blocs et les écrans
    blocks, screens, all_responsibilities = analyser_trajectoires(points, ball_positions, players_info, path)

    # Affichage des blocs et des écrans détectés
    for block in blocks:
        ax.plot([block[0][0], block[1][0]], [block[0][1], block[1][1]], color='yellow', lw=2, label='Bloc')
    
    for screen in screens:
        ax.plot([screen[1][0], screen[2][0]], [screen[1][1], screen[2][1]], color='purple', lw=2, label='Écran')
    
    # Configuration finale de l'affichage
    ax.set_title("Analyse complète des trajectoires, Voronoi, Blocs et Écrans")
    ax.legend(loc='upper left', bbox_to_anchor=(1, 1), title="Actions sur le terrain")

    plt.show()
