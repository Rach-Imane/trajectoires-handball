import numpy as np
import matplotlib.pyplot as plt
import voronoi as vo
import trajectoires as tj
import pandas as pd
import json

def main(file_path):
    
    data = vo.load_data(file_path)
    path_image ='data_handball/terrain3.png'
    
    points, ball , joueurs = vo.positions_joueurs(data)
    vitesses, accelerations = vo.calcul_vitesse_acceleration(points)

    team_colors = {
    'Algeria': 'green',
    'France': 'red'
}
    #fig, ax = plt.subplots(figsize=(10, 10))

    vo.voronoi(points,ball,joueurs,path_image,vitesses,accelerations)
    #vo.delaunay(points,path_image,1000)


    
if __name__ == '__main__':
    file_path = 'data_handball/15_01_26_France_Mens_Handball_v_Argentina_Mens_Handball.json'
    main(file_path)