"""
Module de traitement des données WRF
Gère le traitement, la conversion et l'export des données météorologiques
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import xarray as xr
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.colors as colors
from io import BytesIO
import base64

class WRFDataProcessor:
    def __init__(self):
        self.data_directory = 'data'
        self.output_directory = 'static/images'
        
        # Configuration des paramètres météorologiques
        self.parameter_config = {
            'temperature': {
                'name': 'Température',
                'unit': '°C',
                'colormap': 'RdYlBu_r',
                'levels': np.linspace(-20, 40, 21),
                'format': '.1f'
            },
            'precipitation': {
                'name': 'Précipitations', 
                'unit': 'mm/h',
                'colormap': 'Blues',
                'levels': np.linspace(0, 20, 21),
                'format': '.1f'
            },
            'wind': {
                'name': 'Vitesse du vent',
                'unit': 'm/s', 
                'colormap': 'Greens',
                'levels': np.linspace(0, 30, 16),
                'format': '.1f'
            },
            'pressure': {
                'name': 'Pression atmosphérique',
                'unit': 'hPa',
                'colormap': 'viridis',
                'levels': np.linspace(950, 1050, 21),
                'format': '.0f'
            }
        }
    
    def load_wrf_data(self, file_path):
        """
        Charge un fichier NetCDF WRF
        """
        try:
            dataset = xr.open_dataset(file_path)
            return dataset
        except Exception as e:
            print(f"Erreur lors du chargement du fichier WRF: {e}")
            return None
    
    def extract_parameter(self, dataset, parameter, time_index=0, level_index=0):
        """
        Extrait un paramètre spécifique du dataset WRF
        """
        try:
            # Mapping des noms de variables WRF
            variable_mapping = {
                'temperature': 'T2',      # Température à 2m
                'precipitation': 'RAINC', # Précipitations cumulées 
                'wind': 'U10',           # Composante U du vent à 10m
                'pressure': 'PSFC'       # Pression de surface
            }
            
            var_name = variable_mapping.get(parameter)
            if not var_name or var_name not in dataset.variables:
                raise ValueError(f"Paramètre {parameter} non trouvé dans le dataset")
            
            # Extraire les données
            data = dataset[var_name]
            
            # Sélectionner le temps et niveau si nécessaire
            if 'Time' in data.dims:
                data = data.isel(Time=time_index)
            
            if len(data.dims) > 2:  # Si il y a une dimension verticale
                data = data.isel({data.dims[0]: level_index})
            
            return data.values
        
        except Exception as e:
            print(f"Erreur lors de l'extraction du paramètre {parameter}: {e}")
            return None
    
    def create_weather_image(self, data, parameter, lat, lon, output_path, 
                           title=None, timestamp=None):
        """
        Crée une image PNG à partir des données météorologiques
        """
        try:
            config = self.parameter_config.get(parameter, {})
            
            # Configuration de la figure
            plt.figure(figsize=(12, 8), dpi=150)
            
            # Créer la projection de carte (basique)
            extent = [lon.min(), lon.max(), lat.min(), lat.max()]
            
            # Créer le contour rempli
            contour = plt.contourf(
                lon, lat, data,
                levels=config.get('levels', 20),
                cmap=config.get('colormap', 'viridis'),
                extend='both'
            )
            
            # Ajouter les isolignes
            contour_lines = plt.contour(
                lon, lat, data,
                levels=config.get('levels', 20),
                colors='black',
                linewidths=0.5,
                alpha=0.6
            )
            
            # Labels sur les isolignes
            plt.clabel(contour_lines, inline=True, fontsize=8, fmt=config.get('format', '.1f'))
            
            # Barre de couleurs
            cbar = plt.colorbar(contour, shrink=0.8)
            cbar.set_label(f"{config.get('name', parameter)} ({config.get('unit', '')})")
            
            # Titre
            if title:
                plt.title(title, fontsize=14, fontweight='bold')
            elif timestamp:
                plt.title(f"{config.get('name', parameter)} - {timestamp}", 
                         fontsize=14, fontweight='bold')
            
            # Labels des axes
            plt.xlabel('Longitude')
            plt.ylabel('Latitude')
            
            # Grille
            plt.grid(True, alpha=0.3)
            
            # Sauvegarder avec transparence
            plt.savefig(
                output_path,
                dpi=150,
                bbox_inches='tight',
                transparent=True,
                facecolor='none',
                edgecolor='none'
            )
            
            plt.close()
            
            print(f"Image créée: {output_path}")
            return True
            
        except Exception as e:
            print(f"Erreur lors de la création de l'image: {e}")
            return False
    
    def process_wrf_output(self, model_name, wrf_file_path, output_dir):
        """
        Traite un fichier de sortie WRF et génère toutes les images
        """
        try:
            # Charger le dataset
            dataset = self.load_wrf_data(wrf_file_path)
            if dataset is None:
                return False
            
            # Extraire les coordonnées
            lat = dataset['XLAT'].values[0]  # Premier pas de temps
            lon = dataset['XLONG'].values[0]
            
            # Extraire les temps
            times = dataset['Times'].values if 'Times' in dataset else [0]
            
            # Traiter chaque paramètre
            for parameter in self.parameter_config.keys():
                param_dir = os.path.join(output_dir, model_name, parameter)
                os.makedirs(param_dir, exist_ok=True)
                
                # Traiter chaque pas de temps
                for time_idx, time_val in enumerate(times):
                    # Extraire les données
                    data = self.extract_parameter(dataset, parameter, time_idx)
                    if data is None:
                        continue
                    
                    # Convertir le temps en string
                    if hasattr(time_val, 'astype'):
                        time_str = str(time_val.astype('datetime64[s]')).replace(':', '-')
                    else:
                        time_str = f"time_{time_idx:03d}"
                    
                    # Créer l'image
                    output_path = os.path.join(param_dir, f"{time_str}.png")
                    
                    success = self.create_weather_image(
                        data, parameter, lat, lon, output_path,
                        title=f"{model_name.upper()} - {self.parameter_config[parameter]['name']}",
                        timestamp=time_str
                    )
                    
                    if not success:
                        print(f"Échec de création de l'image pour {parameter} à {time_str}")
            
            dataset.close()
            return True
            
        except Exception as e:
            print(f"Erreur lors du traitement du fichier WRF: {e}")
            return False
    
    def generate_mock_observations(self, parameter, num_stations=20):
        """
        Génère des données d'observation factices pour les tests
        """
        try:
            # Coordonnées approximatives de stations en France
            france_bounds = {
                'lat_min': 42.0, 'lat_max': 51.5,
                'lon_min': -5.0, 'lon_max': 9.5
            }
            
            observations = []
            
            for i in range(num_stations):
                # Position aléatoire
                lat = np.random.uniform(france_bounds['lat_min'], france_bounds['lat_max'])
                lon = np.random.uniform(france_bounds['lon_min'], france_bounds['lon_max'])
                
                # Valeur selon le paramètre
                if parameter == 'temperature':
                    value = np.random.normal(15, 8)  # Température moyenne 15°C
                elif parameter == 'precipitation':
                    value = np.random.exponential(2)  # Distribution exponentielle
                elif parameter == 'wind':
                    value = np.random.gamma(2, 3)  # Distribution gamma
                elif parameter == 'pressure':
                    value = np.random.normal(1013, 15)  # Pression normale
                else:
                    value = np.random.normal(0, 1)
                
                observation = {
                    'station_id': f"station_{i:03d}",
                    'name': f"Station {i+1}",
                    'latitude': round(lat, 4),
                    'longitude': round(lon, 4),
                    'value': round(value, 2),
                    'timestamp': datetime.now().isoformat(),
                    'parameter': parameter,
                    'unit': self.parameter_config.get(parameter, {}).get('unit', '')
                }
                
                observations.append(observation)
            
            return observations
            
        except Exception as e:
            print(f"Erreur lors de la génération des observations: {e}")
            return []
    
    def export_to_csv(self, data, filename=None):
        """
        Exporte les données vers un fichier CSV
        """
        try:
            if filename is None:
                filename = f"wrf_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            export_path = os.path.join('data', 'exports', filename)
            os.makedirs(os.path.dirname(export_path), exist_ok=True)
            
            # Convertir en DataFrame si nécessaire
            if isinstance(data, dict):
                df = pd.DataFrame(data)
            elif isinstance(data, list):
                df = pd.DataFrame(data)
            else:
                df = data
            
            # Sauvegarder
            df.to_csv(export_path, index=False, encoding='utf-8')
            
            print(f"Export CSV créé: {export_path}")
            return export_path
            
        except Exception as e:
            print(f"Erreur lors de l'export CSV: {e}")
            return None
    
    def export_to_json(self, data, filename=None):
        """
        Exporte les données vers un fichier JSON
        """
        try:
            if filename is None:
                filename = f"wrf_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            export_path = os.path.join('data', 'exports', filename)
            os.makedirs(os.path.dirname(export_path), exist_ok=True)
            
            # Sauvegarder
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            
            print(f"Export JSON créé: {export_path}")
            return export_path
            
        except Exception as e:
            print(f"Erreur lors de l'export JSON: {e}")
            return None
    
    def get_available_timestamps(self, model, parameter):
        """
        Récupère les timestamps disponibles pour un modèle et paramètre
        """
        try:
            param_dir = os.path.join(self.output_directory, model, parameter)
            
            if not os.path.exists(param_dir):
                return []
            
            # Lister les fichiers PNG
            png_files = [f for f in os.listdir(param_dir) if f.endswith('.png')]
            
            # Extraire les timestamps
            timestamps = [os.path.splitext(f)[0] for f in png_files]
            timestamps.sort()
            
            return timestamps
            
        except Exception as e:
            print(f"Erreur lors de la récupération des timestamps: {e}")
            return []
    
    def create_difference_image(self, data1, data2, parameter, lat, lon, output_path, 
                              title="Différence entre modèles"):
        """
        Crée une image de différence entre deux jeux de données
        """
        try:
            diff_data = data1 - data2
            
            # Configuration spéciale pour les différences
            config = {
                'name': 'Différence',
                'unit': self.parameter_config.get(parameter, {}).get('unit', ''),
                'colormap': 'RdBu_r',  # Rouge pour positif, bleu pour négatif
                'levels': np.linspace(-10, 10, 21),
                'format': '.2f'
            }
            
            # Créer l'image comme d'habitude
            return self.create_weather_image_with_config(
                diff_data, config, lat, lon, output_path, title
            )
            
        except Exception as e:
            print(f"Erreur lors de la création de l'image de différence: {e}")
            return False
    
    def create_weather_image_with_config(self, data, config, lat, lon, output_path, title):
        """
        Version générique de create_weather_image avec configuration personnalisée
        """
        try:
            plt.figure(figsize=(12, 8), dpi=150)
            
            # Contour rempli
            contour = plt.contourf(
                lon, lat, data,
                levels=config.get('levels', 20),
                cmap=config.get('colormap', 'viridis'),
                extend='both'
            )
            
            # Isolignes
            contour_lines = plt.contour(
                lon, lat, data,
                levels=config.get('levels', 20),
                colors='black',
                linewidths=0.5,
                alpha=0.6
            )
            
            plt.clabel(contour_lines, inline=True, fontsize=8, fmt=config.get('format', '.1f'))
            
            # Barre de couleurs
            cbar = plt.colorbar(contour, shrink=0.8)
            cbar.set_label(f"{config.get('name', '')} ({config.get('unit', '')})")
            
            plt.title(title, fontsize=14, fontweight='bold')
            plt.xlabel('Longitude')
            plt.ylabel('Latitude')
            plt.grid(True, alpha=0.3)
            
            plt.savefig(
                output_path,
                dpi=150,
                bbox_inches='tight',
                transparent=True,
                facecolor='none'
            )
            
            plt.close()
            return True
            
        except Exception as e:
            print(f"Erreur lors de la création de l'image: {e}")
            return False