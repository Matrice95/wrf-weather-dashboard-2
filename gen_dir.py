import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import os
import random
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.colors as colors

# Créer la structure de dossiers
def create_directory_structure():
    """Crée la structure de dossiers pour les fichiers de test"""
    base_dirs = [
        'static/images/model_a/temperature',
        'static/images/model_a/precipitation', 
        'static/images/model_a/wind',
        'static/images/model_a/pressure',
        'static/images/model_b/temperature',
        'static/images/model_b/precipitation',
        'static/images/model_b/wind', 
        'static/images/model_b/pressure',
        'data/excel_files'
    ]
    
    for directory in base_dirs:
        os.makedirs(directory, exist_ok=True)
        print(f"Dossier créé: {directory}")

create_directory_structure()

# Coordonnées de la Côte d'Ivoire
COTE_IVOIRE_BOUNDS = {
    'north': 10.5,   # Latitude nord
    'south': 4.3,    # Latitude sud  
    'east': -2.5,    # Longitude est
    'west': -8.5     # Longitude ouest
}

print("Coordonnées de la Côte d'Ivoire:", COTE_IVOIRE_BOUNDS)