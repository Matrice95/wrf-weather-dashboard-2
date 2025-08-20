"""
Module de calcul des biais et statistiques de comparaison pour les modèles WRF
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from scipy import stats
import json
import os

class BiasCalculator:
    def __init__(self):
        self.metrics = {}
        self.comparison_data = {}
    
    def calculate_basic_statistics(self, observed, predicted):
        """
        Calcule les statistiques de base entre observations et prédictions
        """
        try:
            # Masquer les valeurs manquantes
            mask = ~(np.isnan(observed) | np.isnan(predicted))
            obs_clean = observed[mask]
            pred_clean = predicted[mask]
            
            if len(obs_clean) == 0:
                return None
            
            # Statistiques de base
            stats_dict = {
                'n_samples': len(obs_clean),
                'mean_observed': float(np.mean(obs_clean)),
                'mean_predicted': float(np.mean(pred_clean)),
                'std_observed': float(np.std(obs_clean)),
                'std_predicted': float(np.std(pred_clean)),
                
                # Erreurs
                'bias': float(np.mean(pred_clean - obs_clean)),
                'mae': float(np.mean(np.abs(pred_clean - obs_clean))),
                'rmse': float(np.sqrt(np.mean((pred_clean - obs_clean)**2))),
                'mse': float(np.mean((pred_clean - obs_clean)**2)),
                
                # Corrélation
                'correlation': float(np.corrcoef(obs_clean, pred_clean)[0,1]),
                'r_squared': float(np.corrcoef(obs_clean, pred_clean)[0,1]**2),
                
                # Erreurs relatives
                'mean_absolute_percentage_error': float(np.mean(np.abs((obs_clean - pred_clean) / obs_clean)) * 100),
                'normalized_rmse': float(np.sqrt(np.mean((pred_clean - obs_clean)**2)) / np.mean(obs_clean) * 100)
            }
            
            return stats_dict
            
        except Exception as e:
            print(f"Erreur lors du calcul des statistiques: {e}")
            return None
    
    def calculate_model_bias(self, model_a, model_b, parameter, timestamp):
        """
        Calcule le biais entre deux modèles WRF
        """
        try:
            # Simuler des données de modèles (à remplacer par le chargement réel)
            data_a = self.load_model_data(model_a, parameter, timestamp)
            data_b = self.load_model_data(model_b, parameter, timestamp)
            
            if data_a is None or data_b is None:
                return {'error': 'Impossible de charger les données des modèles'}
            
            # Calculer les statistiques de comparaison
            stats = self.calculate_basic_statistics(data_a['values'], data_b['values'])
            
            if stats is None:
                return {'error': 'Impossible de calculer les statistiques'}
            
            # Ajouter des informations spécifiques à la comparaison de modèles
            comparison_results = {
                'model_a': model_a,
                'model_b': model_b, 
                'parameter': parameter,
                'timestamp': timestamp,
                'statistics': stats,
                'difference_map': self.create_difference_data(data_a, data_b),
                'spatial_correlation': self.calculate_spatial_correlation(data_a['values'], data_b['values'])
            }
            
            return comparison_results
            
        except Exception as e:
            print(f"Erreur lors du calcul du biais entre modèles: {e}")
            return {'error': str(e)}
    
    def calculate_bias_statistics(self, model, parameter, time_range):
        """
        Calcule des statistiques de biais sur une période donnée
        """
        try:
            all_stats = []
            
            for timestamp in time_range:
                # Charger les données du modèle et les observations
                model_data = self.load_model_data(model, parameter, timestamp)
                obs_data = self.load_observation_data(parameter, timestamp)
                
                if model_data is None or obs_data is None:
                    continue
                
                # Interpoler les observations aux points de grille du modèle
                interpolated_obs = self.interpolate_observations(obs_data, model_data['grid'])
                
                # Calculer les statistiques
                stats = self.calculate_basic_statistics(interpolated_obs, model_data['values'])
                
                if stats is not None:
                    stats['timestamp'] = timestamp
                    all_stats.append(stats)
            
            if not all_stats:
                return {'error': 'Aucune statistique calculée'}
            
            # Calculer les statistiques agrégées
            df = pd.DataFrame(all_stats)
            
            aggregated_stats = {
                'time_range': time_range,
                'model': model,
                'parameter': parameter,
                'n_periods': len(all_stats),
                
                # Moyennes des métriques
                'mean_bias': float(df['bias'].mean()),
                'mean_mae': float(df['mae'].mean()),
                'mean_rmse': float(df['rmse'].mean()),
                'mean_correlation': float(df['correlation'].mean()),
                'mean_r_squared': float(df['r_squared'].mean()),
                
                # Variabilité temporelle
                'bias_std': float(df['bias'].std()),
                'mae_std': float(df['mae'].std()),
                'rmse_std': float(df['rmse'].std()),
                
                # Tendances
                'bias_trend': self.calculate_trend(df['bias'].values),
                'mae_trend': self.calculate_trend(df['mae'].values),
                
                # Données détaillées pour les graphiques
                'time_series': all_stats
            }
            
            return aggregated_stats
            
        except Exception as e:
            print(f"Erreur lors du calcul des statistiques de biais: {e}")
            return {'error': str(e)}
    
    def load_model_data(self, model, parameter, timestamp):
        """
        Charge les données d'un modèle (simulation pour le moment)
        """
        try:
            # Dans un cas réel, ceci chargerait les données depuis les fichiers NetCDF
            # Pour la démo, on simule des données
            
            # Grille simple 50x50
            grid_size = 50
            lat = np.linspace(42, 52, grid_size)
            lon = np.linspace(-5, 10, grid_size)
            
            # Générer des données selon le paramètre
            if parameter == 'temperature':
                # Température avec gradient latitudinal et bruit
                base_temp = 20 - (lat[:, np.newaxis] - 47) * 2
                noise = np.random.normal(0, 2, (grid_size, grid_size))
                values = base_temp + noise
                
            elif parameter == 'precipitation':
                # Précipitations avec structure spatiale
                values = np.random.exponential(2, (grid_size, grid_size))
                
            elif parameter == 'wind':
                # Vent avec structure
                values = np.random.gamma(2, 3, (grid_size, grid_size))
                
            elif parameter == 'pressure':
                # Pression avec gradient
                base_pressure = 1013 + np.random.normal(0, 10, (grid_size, grid_size))
                values = base_pressure
                
            else:
                values = np.random.normal(0, 1, (grid_size, grid_size))
            
            # Ajouter un biais systématique différent selon le modèle
            if model == 'model_a':
                bias_factor = 1.0
            else:  # model_b
                bias_factor = 1.1  # Biais de +10%
            
            values = values * bias_factor
            
            return {
                'values': values,
                'grid': {'lat': lat, 'lon': lon},
                'timestamp': timestamp,
                'model': model,
                'parameter': parameter
            }
            
        except Exception as e:
            print(f"Erreur lors du chargement des données du modèle: {e}")
            return None
    
    def load_observation_data(self, parameter, timestamp):
        """
        Charge les données d'observation (simulation pour le moment)
        """
        try:
            # Simuler des observations ponctuelles
            num_stations = 20
            
            # Positions des stations en France
            stations_lat = np.random.uniform(42, 52, num_stations)
            stations_lon = np.random.uniform(-5, 10, num_stations)
            
            # Valeurs observées avec bruit
            if parameter == 'temperature':
                base_values = 20 - (stations_lat - 47) * 2
                observed_values = base_values + np.random.normal(0, 1, num_stations)
                
            elif parameter == 'precipitation':
                observed_values = np.random.exponential(1.5, num_stations)
                
            elif parameter == 'wind':
                observed_values = np.random.gamma(1.8, 2.5, num_stations)
                
            elif parameter == 'pressure':
                observed_values = np.random.normal(1013, 8, num_stations)
                
            else:
                observed_values = np.random.normal(0, 1, num_stations)
            
            return {
                'values': observed_values,
                'latitudes': stations_lat,
                'longitudes': stations_lon,
                'timestamp': timestamp,
                'parameter': parameter
            }
            
        except Exception as e:
            print(f"Erreur lors du chargement des observations: {e}")
            return None
    
    def interpolate_observations(self, obs_data, model_grid):
        """
        Interpole les observations ponctuelles sur la grille du modèle
        """
        try:
            from scipy.interpolate import griddata
            
            # Points d'observation
            obs_points = np.column_stack((obs_data['latitudes'], obs_data['longitudes']))
            obs_values = obs_data['values']
            
            # Grille du modèle
            lat_grid, lon_grid = np.meshgrid(model_grid['lat'], model_grid['lon'])
            model_points = np.column_stack((lat_grid.ravel(), lon_grid.ravel()))
            
            # Interpolation
            interpolated = griddata(
                obs_points, obs_values, model_points, 
                method='linear', fill_value=np.nan
            )
            
            return interpolated.reshape(lat_grid.shape)
            
        except Exception as e:
            print(f"Erreur lors de l'interpolation: {e}")
            return np.full(model_grid['lat'].shape, np.nan)
    
    def calculate_spatial_correlation(self, data_a, data_b):
        """
        Calcule la corrélation spatiale entre deux champs
        """
        try:
            # Aplatir les données
            flat_a = data_a.flatten()
            flat_b = data_b.flatten()
            
            # Masquer les NaN
            mask = ~(np.isnan(flat_a) | np.isnan(flat_b))
            
            if np.sum(mask) < 2:
                return np.nan
            
            correlation = np.corrcoef(flat_a[mask], flat_b[mask])[0, 1]
            return float(correlation)
            
        except Exception as e:
            print(f"Erreur lors du calcul de la corrélation spatiale: {e}")
            return np.nan
    
    def create_difference_data(self, data_a, data_b):
        """
        Crée les données de différence pour la visualisation
        """
        try:
            difference = data_a['values'] - data_b['values']
            
            return {
                'difference': difference.tolist(),
                'min_diff': float(np.nanmin(difference)),
                'max_diff': float(np.nanmax(difference)),
                'mean_diff': float(np.nanmean(difference)),
                'std_diff': float(np.nanstd(difference))
            }
            
        except Exception as e:
            print(f"Erreur lors de la création des données de différence: {e}")
            return None
    
    def calculate_trend(self, values):
        """
        Calcule la tendance linéaire d'une série temporelle
        """
        try:
            if len(values) < 2:
                return {'slope': 0, 'p_value': 1, 'significant': False}
            
            x = np.arange(len(values))
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, values)
            
            return {
                'slope': float(slope),
                'intercept': float(intercept),
                'r_value': float(r_value),
                'p_value': float(p_value),
                'std_error': float(std_err),
                'significant': p_value < 0.05
            }
            
        except Exception as e:
            print(f"Erreur lors du calcul de la tendance: {e}")
            return {'slope': 0, 'p_value': 1, 'significant': False}
    
    def generate_bias_report(self, model, parameter, time_range, output_path=None):
        """
        Génère un rapport complet de biais
        """
        try:
            # Calculer les statistiques
            stats = self.calculate_bias_statistics(model, parameter, time_range)
            
            if 'error' in stats:
                return stats
            
            # Créer le rapport
            report = {
                'metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'model': model,
                    'parameter': parameter,
                    'time_range': time_range,
                    'n_periods': stats['n_periods']
                },
                
                'summary': {
                    'overall_bias': stats['mean_bias'],
                    'overall_accuracy': stats['mean_mae'],
                    'overall_precision': stats['mean_rmse'],
                    'overall_correlation': stats['mean_correlation'],
                    'bias_consistency': stats['bias_std'],
                    'improving_trend': stats['bias_trend']['significant'] and stats['bias_trend']['slope'] < 0
                },
                
                'detailed_statistics': stats,
                
                'recommendations': self.generate_recommendations(stats)
            }
            
            # Sauvegarder si un chemin est fourni
            if output_path:
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(report, f, ensure_ascii=False, indent=2)
            
            return report
            
        except Exception as e:
            print(f"Erreur lors de la génération du rapport: {e}")
            return {'error': str(e)}
    
    def generate_recommendations(self, stats):
        """
        Génère des recommandations basées sur les statistiques
        """
        recommendations = []
        
        try:
            # Analyse du biais
            mean_bias = abs(stats['mean_bias'])
            if mean_bias > 2:  # Seuil à adapter selon le paramètre
                recommendations.append({
                    'type': 'warning',
                    'message': f'Biais systématique important détecté ({stats["mean_bias"]:.2f})',
                    'action': 'Considérer un ajustement post-traitement'
                })
            
            # Analyse de la corrélation
            if stats['mean_correlation'] < 0.7:
                recommendations.append({
                    'type': 'warning',
                    'message': f'Corrélation faible avec les observations ({stats["mean_correlation"]:.2f})',
                    'action': 'Vérifier les paramètres du modèle et les conditions aux limites'
                })
            
            # Analyse de la tendance
            if stats['bias_trend']['significant']:
                trend_direction = 'amélioration' if stats['bias_trend']['slope'] < 0 else 'dégradation'
                recommendations.append({
                    'type': 'info',
                    'message': f'Tendance significative du biais: {trend_direction}',
                    'action': f'Surveiller l\'évolution sur une période plus longue'
                })
            
            # Recommandations générales
            if stats['mean_rmse'] > stats['mean_mae'] * 1.5:
                recommendations.append({
                    'type': 'info',
                    'message': 'Présence d\'erreurs importantes occasionnelles',
                    'action': 'Analyser les événements extrêmes séparément'
                })
            
            return recommendations
            
        except Exception as e:
            print(f"Erreur lors de la génération des recommandations: {e}")
            return []