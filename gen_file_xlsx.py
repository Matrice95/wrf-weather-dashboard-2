import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import os
import random
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.colors as colors

# Générer le fichier Excel pour les comparaisons
def generate_comparison_excel():
    """Génère un fichier Excel avec des données de comparaison fictives"""
    
    # Génération des timestamps (même logique que les images)
    base_time = datetime(2025, 8, 20, 0, 0, 0)
    timestamps = []
    
    for i in range(40):
        forecast_time = base_time + timedelta(hours=i*3)
        timestamps.append(forecast_time)
    
    # Villes principales de Côte d'Ivoire avec coordonnées
    cities = [
        {'name': 'Abidjan', 'lat': 5.345, 'lon': -4.024},
        {'name': 'Bouaké', 'lat': 7.687, 'lon': -5.033},
        {'name': 'Yamoussoukro', 'lat': 6.817, 'lon': -5.283},
        {'name': 'Korhogo', 'lat': 9.458, 'lon': -5.629},
        {'name': 'Daloa', 'lat': 6.878, 'lon': -6.450},
        {'name': 'San-Pédro', 'lat': 4.745, 'lon': -6.636},
        {'name': 'Man', 'lat': 7.404, 'lon': -7.554},
        {'name': 'Gagnoa', 'lat': 6.132, 'lon': -5.933}
    ]
    
    # Paramètres météorologiques
    parameters = ['temperature', 'precipitation', 'wind', 'pressure']
    
    # Créer les données pour chaque paramètre
    all_data = []
    
    for param in parameters:
        for city in cities:
            for timestamp in timestamps:
                # Simuler des valeurs réalistes selon le paramètre
                if param == 'temperature':
                    model_a_value = np.random.normal(26, 3)  # Température moyenne 26°C
                    model_b_value = model_a_value + np.random.normal(0, 1.5)  # Avec biais
                    observed_value = model_a_value + np.random.normal(0, 1)  # Observations
                    unit = '°C'
                    
                elif param == 'precipitation':
                    model_a_value = np.random.exponential(3)  # Distribution exponentielle
                    model_b_value = model_a_value * np.random.uniform(0.8, 1.2)
                    observed_value = model_a_value + np.random.normal(0, 1)
                    unit = 'mm/h'
                    
                elif param == 'wind':
                    model_a_value = np.random.gamma(2, 3)  # Vitesse du vent
                    model_b_value = model_a_value + np.random.normal(0, 1)
                    observed_value = model_a_value + np.random.normal(0, 0.8)
                    unit = 'm/s'
                    
                else:  # pressure
                    model_a_value = np.random.normal(1013, 8)  # Pression atmosphérique
                    model_b_value = model_a_value + np.random.normal(0, 2)
                    observed_value = model_a_value + np.random.normal(0, 1.5)
                    unit = 'hPa'
                
                # S'assurer que les valeurs sont positives pour certains paramètres
                if param in ['precipitation', 'wind']:
                    model_a_value = max(0, model_a_value)
                    model_b_value = max(0, model_b_value)
                    observed_value = max(0, observed_value)
                
                # Ajouter la ligne de données
                row = {
                    'timestamp': timestamp,
                    'city': city['name'],
                    'latitude': city['lat'],
                    'longitude': city['lon'],
                    'parameter': param,
                    'unit': unit,
                    'model_a_value': round(model_a_value, 2),
                    'model_b_value': round(model_b_value, 2),
                    'observed_value': round(observed_value, 2),
                    'bias_a': round(model_a_value - observed_value, 2),
                    'bias_b': round(model_b_value - observed_value, 2),
                    'absolute_error_a': round(abs(model_a_value - observed_value), 2),
                    'absolute_error_b': round(abs(model_b_value - observed_value), 2)
                }
                
                all_data.append(row)
    
    # Créer le DataFrame
    df = pd.DataFrame(all_data)
    
    # Sauvegarder en Excel
    excel_path = 'data/excel_files/comparison_data.xlsx'
    
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        # Feuille principale avec toutes les données
        df.to_excel(writer, sheet_name='All_Data', index=False)
        
        # Feuilles séparées par paramètre
        for param in parameters:
            param_data = df[df['parameter'] == param]
            param_data.to_excel(writer, sheet_name=param.capitalize(), index=False)
        
        # Feuille de résumé statistique
        summary_stats = []
        for param in parameters:
            param_data = df[df['parameter'] == param]
            stats = {
                'Parameter': param,
                'Unit': param_data['unit'].iloc[0],
                'Mean_ModelA': param_data['model_a_value'].mean(),
                'Mean_ModelB': param_data['model_b_value'].mean(),
                'Mean_Observed': param_data['observed_value'].mean(),
                'Mean_Bias_A': param_data['bias_a'].mean(),
                'Mean_Bias_B': param_data['bias_b'].mean(),
                'MAE_A': param_data['absolute_error_a'].mean(),
                'MAE_B': param_data['absolute_error_b'].mean(),
                'RMSE_A': np.sqrt((param_data['bias_a']**2).mean()),
                'RMSE_B': np.sqrt((param_data['bias_b']**2).mean()),
                'Correlation_A_Obs': param_data[['model_a_value', 'observed_value']].corr().iloc[0,1],
                'Correlation_B_Obs': param_data[['model_b_value', 'observed_value']].corr().iloc[0,1]
            }
            summary_stats.append(stats)
        
        summary_df = pd.DataFrame(summary_stats)
        summary_df.to_excel(writer, sheet_name='Summary_Statistics', index=False)
    
    print(f"✅ Fichier Excel créé: {excel_path}")
    print(f"Nombre total de lignes: {len(df)}")
    print(f"Paramètres: {parameters}")
    print(f"Villes: {[city['name'] for city in cities]}")
    print(f"Période: {timestamps[0]} à {timestamps[-1]}")
    
    return excel_path, df

# Générer le fichier Excel
excel_file, comparison_df = generate_comparison_excel()
print(f"\nStructure du fichier Excel:")
print(comparison_df.head())