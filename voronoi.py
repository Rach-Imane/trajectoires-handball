import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import Voronoi, voronoi_plot_2d , Delaunay
import matplotlib.image as mpimg
import os
from matplotlib.animation import FuncAnimation, FFMpegWriter

import trajectoires as tj


def load_data(file_path):
    with open(file_path, 'r') as f:
        data = json.load(f) 
    return data

############################################################### Extraction data ################################
def positions_joueurs(data):
    points = {}  
    ball_positions = {}
    players_info = {}
    substitutions = {}
    
    duree = data["resume"]["first_half"]["max_ts"]
    events = data.get("events", {})
    
    for time, event in events.items():
        if "Event" in event and event["Event"] == "Substitution":
            substitutions[float(time)] = {
                "Player1": event["Player1"],  
                "Player2": event["Player2"],  
                "XPos": event["XPos"],  
                "YPos": event["YPos"],  
            }

    
    for half in ['first_half', 'second_half']:
        if half in data:
            for time, info in data[half].items():
                point = {}
                ball_position = None
                
                # Si nous sommes dans la seconde mi-temps on ajuste le temps
                if half == 'second_half':
                    time = float(time) + duree  

                # Appliquer les substitutions pour chaque temps
                if float(time) in substitutions:
                    substitution = substitutions[float(time)]
                    player_in = substitution['Player2']
                    player_out = substitution['Player1']
                    
                    # Appliquer la substitution : remplace Player1 par Player2
                    if player_in in info and player_out in info:
                        info[player_in] = info.pop(player_out)  


                for player, position in info.items():
                    
                    if player != "ball" and 'x' in position and 'y' in position:
                        x = float(position['x']) / 100  
                        y = float(position['y']) / 100
                        point[player] = (x, y)  
                        team = data["resume"]["players"][player]["team"]  
                        number = data["resume"]["players"][player]["number"]
                        players_info[player] = {"number": number, "team": team}
                        
                    elif  player == "ball" and 'x' in position and 'y' in position :
                        x = float(position['x']) / 100  
                        y = float(position['y']) / 100
                        ball_position = (x, y)  
                
                points[float(time)] = point  
                ball_positions[float(time)] = ball_position  
                
    
    return points , ball_positions , players_info
 

################################################### Calcul vitesses/Acc ###########################################""
def calcul_vitesse_acceleration(points):
    first_time = next(iter(points))
    
    vitesses = {player: [] for player in points[first_time]} 
    accelerations = {player: [] for player in points[first_time]}  
   
    time_keys = sorted(points.keys())
    
    # Vitesses 
    for i in range(1, len(time_keys)):
        current_time = time_keys[i]
        prev_time = time_keys[i - 1]
        current_points = points[current_time]
        prev_points = points[prev_time]

        current_positions = {player: (float(x), float(y)) for player, (x, y) in current_points.items()}
        prev_positions = {player: (float(x), float(y)) for player, (x, y) in prev_points.items()}
        
        time_ecoule = current_time - prev_time
       
        # nouveaux joueurs 
        for player in current_positions.keys():
            if player not in vitesses:
                vitesses[player] = []
            if player not in accelerations:
                accelerations[player] = []
                
        for player in current_positions:
            if player in prev_positions:
                distance = np.linalg.norm(np.array(current_positions[player]) - np.array(prev_positions[player]))
                vitesse = distance / time_ecoule if time_ecoule > 0 else 0
                vitesses[player].append((current_time,vitesse))
                
    # Accelerations           
    for player in vitesses:
        player_vitesses = vitesses[player]
        for i in range(1, len(player_vitesses)):
            time_diff = player_vitesses[i][0] - player_vitesses[i - 1][0]
            vitesse_diff = player_vitesses[i][1] - player_vitesses[i - 1][1]
            acceleration = vitesse_diff / time_diff if time_diff > 0 else 0
            accelerations[player].append((player_vitesses[i][0], acceleration))
       
    #pprint(vitesses)
    return vitesses, accelerations

##########################################################" Voronoi ###########################################"
def voronoi(points, ball_positions , players_info ,path , vitesses , accelerations  ):
    if not os.path.exists(path):
        raise FileNotFoundError(f"L'image spécifiée n'a pas été trouvée : {path}")
    
    terrain_extent = [-20,20,-10,10]

    fig, ax = plt.subplots()
    ax.set_xlim(terrain_extent[0], terrain_extent[1])
    ax.set_ylim(terrain_extent[2], terrain_extent[3])
    ax.set_xlabel('Coordonnée X')
    ax.set_ylabel('Coordonnée Y')
    ax.grid(True)
    
    x_min, x_max = -30, 30
    y_min, y_max = -20, 20

    joueur_texts =[]
    team_colors ={
        "Algeria" :"green",
        "France" : "red",
    }

    for time, player_positions in points.items():
        for text in joueur_texts :
            text.remove()
            
        joueur_texts.clear()
        
        ax.cla()
        afficher_terrain(path , fig ,ax)
        ax.set_xlim(terrain_extent[0], terrain_extent[1])
        ax.set_ylim(terrain_extent[2], terrain_extent[3])
        
        points_subset = []
        for player, (x, y) in player_positions.items():
            points_subset.append([x, y])
        
        adjusted_points = np.array(points_subset)


        # Calculer et afficher les Voronoï
        if len(adjusted_points) > 0:
            vor = Voronoi(adjusted_points)
            
            for simplex in vor.ridge_vertices:
                if -1 not in simplex: 
                    points = vor.vertices[simplex]

                    clipped_points = np.clip(points, [x_min, y_min], [x_max, y_max])

                    ax.plot(clipped_points[:, 0], clipped_points[:, 1], color='orange', lw=1)


            #voronoi_plot_2d(vor, ax=ax, show_vertices=False, line_colors='orange', line_width=1, alpha=0.5)
        
        joueur_texts = afficher_joueurs(ax, player_positions, players_info, team_colors,vitesses,accelerations,time)

        ball_position = ball_positions.get(time, None)  
        if ball_position:
            ax.scatter([ball_position[0]], [ball_position[1]], color='blue', s=100, label='Ball')
        
        
        ax.set_title(f'Zones de Voronoi à t = {time:.1f} secondes')
        plt.pause(0.1)  
    
    plt.show()  
    
##################################################################### Voronoi avec vitesses ##################################################

# Fonction pour predire le déplacement des joueurs en fct de leur vitesse et accélération
def update_position(player_position, vitesses, delta_t,player ):
    
    vitesse = vitesses.get(player, [])
    
    current_time = 4413.0  
    
    for t, v in vitesse:
        if abs(t - current_time) < delta_t: 
            break
    else:
        vitesse_choisie = 0  

    x, y = player_position
    new_position = (x + vitesse_choisie * delta_t, y)  
    return new_position

def voronoi2(points, ball_positions, players_info, path, vitesses, accelerations):
    if not os.path.exists(path):
        raise FileNotFoundError(f"L'image spécifiée n'a pas été trouvée : {path}")
    
    terrain_extent = [-20, 20, -10, 10]

    fig, ax = plt.subplots()
    ax.set_xlim(terrain_extent[0], terrain_extent[1])
    ax.set_ylim(terrain_extent[2], terrain_extent[3])
    ax.set_xlabel('Coordonnée X')
    ax.set_ylabel('Coordonnée Y')
    ax.grid(True)
    
    x_min, x_max = -30, 30
    y_min, y_max = -20, 20

    joueur_texts =[]
    team_colors = {
        "Algeria": "green",
        "France": "red",
    }

    for time, player_positions in points.items():
        for text in joueur_texts:
            text.remove()
        joueur_texts.clear()
        
        ax.cla()
        afficher_terrain(path , fig , ax) 
        
        points_subset = []
        
        points_subset = []
        for player, (x, y) in player_positions.items():
            new_position = update_position((x, y), vitesses, 0.1, player)
            points_subset.append(new_position)
        
        adjusted_points = np.array(points_subset)
        if len(adjusted_points) > 0:
            vor = Voronoi(adjusted_points)
            
            for simplex in vor.ridge_vertices:
                 if -1 not in simplex:  
                    points = vor.vertices[simplex]

                    clipped_points = np.clip(points, [x_min, y_min], [x_max, y_max])

                    ax.plot(clipped_points[:, 0], clipped_points[:, 1], color='orange', lw=1)

        joueur_texts = afficher_joueurs(ax, player_positions, players_info, team_colors, vitesses, accelerations, time)

        ball_position = ball_positions.get(time, None)
        if ball_position:
            ax.scatter([ball_position[0]], [ball_position[1]], color='blue', s=100, label='Ball')
        
        ax.set_title(f'Zones de Voronoi à t = {time:.1f} secondes')
        plt.pause(0.1) 

    plt.show()  

def afficher_joueurs(ax, player_positions, players_info, team_colors,vitesses ,accelerations,time):
    joueur_texts = []  

    for player, (x, y) in player_positions.items():
        team = players_info[player]["team"]
        number = players_info[player]["number"]
        color = team_colors.get(team, "gray") 

        vitesse = vitesses.get(player, [0, 0])[-1]  
        if isinstance(vitesse, (list, np.ndarray)) and len(vitesse) == 2:
            vx, vy = vitesse
        else:
            vx, vy = 0, 0  
        
        ax.scatter(x, y, color=color, s=300, label=f"Team {team}")
        text = ax.text(x, y, str(number), fontsize=10, color='black', ha='center', va='center')
        joueur_texts.append(text)
        
        if vx != 0 or vy != 0:  
            ax.arrow(x, y, vx * 0.5, vy * 0.5, head_width=0.5, head_length=1, fc='blue', ec='blue')

    return joueur_texts
       
###########################################  graphe delaunay ###################### 

def delaunay(points, path_image, time):

    if time not in points:
        print(f"Pas de positions disponibles pour t = {time}")
        return
    
    joueur_positions = np.array(list(points[time].values()))  
    
    tri = Delaunay(joueur_positions)
    fig, ax = plt.subplots(figsize=(10, 10))
    afficher_terrain(path_image, fig, ax)
    
    ax.triplot(joueur_positions[:, 0], joueur_positions[:, 1], tri.simplices, color='blue', alpha=0.7)
    
    ax.scatter(joueur_positions[:, 0], joueur_positions[:, 1], color='red', s=100, label="Joueurs")
    
    ax.set_title(f"Graphe de Delaunay des joueurs à t = {time:.1f} secondes")
    ax.legend()
    plt.show()
    


    
def afficher_terrain(path , fig , ax ):
    if not os.path.exists(path):
        raise FileNotFoundError(f"L'image spécifiée n'a pas été trouvée : {path}")
    
    img = mpimg.imread(path)
    terrain_extent = [-20, 20, -10, 10]
    
    ax.imshow(img, aspect='auto', extent=terrain_extent, alpha=1)
    ax.set_title('Terrain de Handball')
    ax.set_xlim(terrain_extent[0], terrain_extent[1])
    ax.set_ylim(terrain_extent[2], terrain_extent[3])
    ax.grid(True)


