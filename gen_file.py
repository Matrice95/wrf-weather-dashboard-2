import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import os
import random
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.colors as colors

# Générer des images PNG fictives pour les tests
def generate_test_images():
    """Génère des images PNG fictives pour simuler les sorties WRF"""
    
    # Paramètres météorologiques avec leurs gammes de couleurs
    parameters = {
        'temperature': {
            'colors': ['#000080', '#0000FF', '#00FFFF', '#00FF00', '#FFFF00', '#FF8000', '#FF0000'],
            'range': (18, 35),  # Température typique en Côte d'Ivoire (°C)
            'unit': '°C'
        },
        'precipitation': {
            'colors': ['#FFFFFF', '#E0E0FF', '#8080FF', '#4040FF', '#0000FF', '#000080'],
            'range': (0, 50),   # Précipitations (mm/h)
            'unit': 'mm/h'
        },
        'wind': {
            'colors': ['#CCCCCC', '#99CC99', '#66CC66', '#33CC33', '#009900'],
            'range': (0, 25),   # Vitesse du vent (m/s)
            'unit': 'm/s'
        },
        'pressure': {
            'colors': ['#800080', '#A040A0', '#FFFF00', '#FF8000', '#FF0000'],
            'range': (1005, 1020),  # Pression atmosphérique (hPa)
            'unit': 'hPa'
        }
    }
    
    # Générer les timestamps (prévisions toutes les 3h sur 5 jours)
    base_time = datetime(2025, 8, 20, 0, 0, 0)  # Date actuelle
    timestamps = []
    
    for i in range(40):  # 5 jours * 8 prévisions par jour
        forecast_time = base_time + timedelta(hours=i*3)
        timestamp_str = forecast_time.strftime("%Y-%m-%d_%H-%M")
        timestamps.append(timestamp_str)
    
    print(f"Génération de {len(timestamps)} images par modèle et par paramètre...")
    print(f"Premiers timestamps: {timestamps[:5]}")
    
    # Créer les images pour chaque modèle et paramètre
    for model in ['model_a', 'model_b']:
        for param_name, param_config in parameters.items():
            
            for i, timestamp in enumerate(timestamps):
                # Créer une image de 600x400 pixels
                width, height = 600, 400
                img = Image.new('RGBA', (width, height), (255, 255, 255, 0))
                draw = ImageDraw.Draw(img)
                
                # Générer un pattern météorologique simulé
                colors_list = param_config['colors']
                value_range = param_config['range']
                
                # Créer un gradient avec variation spatiale
                for y in range(0, height, 20):
                    for x in range(0, width, 20):
                        # Simuler des valeurs météo avec variation spatiale et temporelle
                        spatial_var = np.sin(x/50) * np.cos(y/50)
                        temporal_var = np.sin(i/10)  # Variation dans le temps
                        
                        # Valeur normalisée entre 0 et 1
                        norm_value = 0.5 + 0.3 * spatial_var + 0.2 * temporal_var
                        norm_value = max(0, min(1, norm_value))
                        
                        # Choisir la couleur selon la valeur
                        color_idx = int(norm_value * (len(colors_list) - 1))
                        color = colors_list[color_idx]
                        
                        # Convertir hex en RGB
                        hex_color = color.lstrip('#')
                        rgb = tuple(int(hex_color[j:j+2], 16) for j in (0, 2, 4))
                        
                        # Dessiner un petit carré coloré
                        draw.rectangle([x, y, x+18, y+18], fill=(*rgb, 180))
                
                # Ajouter quelques contours pour l'aspect météorologique
                for contour in range(3):
                    center_x = width//2 + random.randint(-150, 150)
                    center_y = height//2 + random.randint(-100, 100)
                    radius = random.randint(50, 150)
                    
                    draw.ellipse([center_x-radius, center_y-radius, 
                                center_x+radius, center_y+radius], 
                               outline=(0, 0, 0, 100), width=2)
                
                # Ajouter le timestamp en watermark
                try:
                    font = ImageFont.load_default()
                except:
                    font = None
                
                # Texte d'information
                info_text = f"{model.upper()} - {param_name} - {timestamp}"
                if font:
                    draw.text((10, 10), info_text, fill=(255, 255, 255, 255), font=font)
                    draw.text((8, 8), info_text, fill=(0, 0, 0, 255), font=font)  # Ombre
                
                # Sauvegarder l'image
                output_path = f"static/images/{model}/{param_name}/{timestamp}.png"
                img.save(output_path, 'PNG')
    
    print(f"✅ Images générées avec succès!")
    return timestamps

# Générer les images de test
test_timestamps = generate_test_images()
print(f"Nombre de timestamps générés: {len(test_timestamps)}")