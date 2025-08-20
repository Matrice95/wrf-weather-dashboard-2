"""
Application Flask corrigée - Version fonctionnelle
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import os
import json
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

app = Flask(__name__)
CORS(app)

# Configuration pour la Côte d'Ivoire
app.config['STATIC_FOLDER'] = 'static'
app.config['UPLOAD_FOLDER'] = 'static/images'

# Coordonnées de la Côte d'Ivoire
COTE_IVOIRE_BOUNDS = {
    'north': 10.5,
    'south': 4.3,
    'east': -2.5,
    'west': -8.5,
    'center_lat': 7.4,
    'center_lon': -5.5
}

@app.route('/')
def index():
    """Page principale du tableau de bord"""
    return render_template('dashboard.html')

@app.route('/api/models')
def get_models():
    """Récupère la liste des modèles WRF disponibles"""
    models = {
        'model_a': {
            'name': 'WRF Model A',
            'description': 'Premier modèle WRF pour la Côte d\'Ivoire',
            'parameters': ['temperature', 'precipitation', 'wind', 'pressure']
        },
        'model_b': {
            'name': 'WRF Model B', 
            'description': 'Deuxième modèle WRF pour la Côte d\'Ivoire',
            'parameters': ['temperature', 'precipitation', 'wind', 'pressure']
        }
    }
    return jsonify(models)

@app.route('/api/parameters')
def get_parameters():
    """Récupère la liste des paramètres météorologiques"""
    parameters = {
        'temperature': {
            'name': 'Température',
            'unit': '°C',
            'colormap': 'RdYlBu_r',
            'min_value': 18,
            'max_value': 35,
            'colors': ['#000080', '#0000FF', '#00FFFF', '#00FF00', '#FFFF00', '#FF8000', '#FF0000'],
            'levels': [18, 20, 22, 24, 26, 28, 30, 32, 35]
        },
        'precipitation': {
            'name': 'Précipitations',
            'unit': 'mm/h',
            'colormap': 'Blues',
            'min_value': 0,
            'max_value': 50,
            'colors': ['#FFFFFF', '#E0E0FF', '#8080FF', '#4040FF', '#0000FF', '#000080'],
            'levels': [0, 2, 5, 10, 20, 30, 50]
        },
        'wind': {
            'name': 'Vent',
            'unit': 'm/s',
            'colormap': 'Greens',
            'min_value': 0,
            'max_value': 25,
            'colors': ['#CCCCCC', '#99CC99', '#66CC66', '#33CC33', '#009900'],
            'levels': [0, 3, 6, 10, 15, 20, 25]
        },
        'pressure': {
            'name': 'Pression',
            'unit': 'hPa',
            'colormap': 'viridis',
            'min_value': 1005,
            'max_value': 1020,
            'colors': ['#800080', '#A040A0', '#FFFF00', '#FF8000', '#FF0000'],
            'levels': [1005, 1008, 1010, 1013, 1016, 1020]
        }
    }
    return jsonify(parameters)

@app.route('/api/current_forecast')
def get_current_forecast():
    """Récupère la prévision la plus récente"""
    try:
        current_time = datetime.now()
        
        # Arrondir à la prévision 3h la plus récente
        hours_since_midnight = current_time.hour
        forecast_hour = (hours_since_midnight // 3) * 3
        
        forecast_time = current_time.replace(hour=forecast_hour, minute=0, second=0, microsecond=0)
        timestamp = forecast_time.strftime("%Y-%m-%d_%H-%M")
        
        return jsonify({
            'current_timestamp': timestamp,
            'forecast_time': forecast_time.isoformat(),
            'next_update': (forecast_time + timedelta(hours=3)).isoformat(),
            'update_interval': 3
        })
        
    except Exception as e:
        print(f"Erreur dans get_current_forecast: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/forecast_timeline')
def get_forecast_timeline():
    """Récupère la timeline des prévisions"""
    try:
        current_time = datetime.now()
        base_time = current_time.replace(minute=0, second=0, microsecond=0)
        
        # Arrondir à la prévision 3h la plus récente
        hours_since_midnight = current_time.hour
        forecast_hour = (hours_since_midnight // 3) * 3
        base_time = base_time.replace(hour=forecast_hour)
        
        # Générer les prévisions
        forecasts = []
        intervals = [3, 6, 9, 12, 24]
        
        for interval in intervals:
            forecast_time = base_time + timedelta(hours=interval)
            timestamp = forecast_time.strftime("%Y-%m-%d_%H-%M")
            
            forecasts.append({
                'timestamp': timestamp,
                'forecast_time': forecast_time.isoformat(),
                'interval_hours': interval,
                'label': f'+{interval}h'
            })
        
        return jsonify({
            'base_time': base_time.isoformat(),
            'forecasts': forecasts
        })
        
    except Exception as e:
        print(f"Erreur dans get_forecast_timeline: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/image/<model>/<parameter>/<timestamp>')
def get_model_image(model, parameter, timestamp):
    """Récupère l'image PNG pour un modèle, paramètre et timestamp donnés"""
    try:
        image_path = os.path.join(
            app.config['UPLOAD_FOLDER'], 
            model, 
            parameter, 
            f"{timestamp}.png"
        )
        
        if os.path.exists(image_path):
            return send_file(image_path, mimetype='image/png')
        else:
            # Créer une image placeholder simple
            from PIL import Image, ImageDraw
            
            # Créer une image placeholder
            img = Image.new('RGBA', (600, 400), (200, 200, 200, 128))
            draw = ImageDraw.Draw(img)
            
            # Texte d'information
            text = f"{model} - {parameter}\n{timestamp}\nImage non disponible"
            draw.text((50, 150), text, fill=(0, 0, 0, 255))
            
            # Sauvegarder temporairement
            temp_path = os.path.join('static', 'temp_placeholder.png')
            img.save(temp_path, 'PNG')
            
            return send_file(temp_path, mimetype='image/png')
            
    except Exception as e:
        print(f"Erreur dans get_model_image: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/available_times/<model>/<parameter>')
def get_available_times(model, parameter):
    """Récupère les timestamps disponibles"""
    try:
        images_dir = os.path.join(app.config['UPLOAD_FOLDER'], model, parameter)
        
        if not os.path.exists(images_dir):
            # Retourner des timestamps par défaut pour la démo
            current_time = datetime.now()
            timestamps = []
            for i in range(8):  # 8 prévisions
                forecast_time = current_time + timedelta(hours=i*3)
                timestamp = forecast_time.strftime("%Y-%m-%d_%H-%M")
                timestamps.append(timestamp)
            return jsonify(timestamps)
        
        # Liste tous les fichiers PNG
        png_files = [f for f in os.listdir(images_dir) if f.endswith('.png')]
        timestamps = [os.path.splitext(f)[0] for f in png_files]
        timestamps.sort()
        
        return jsonify(timestamps)
        
    except Exception as e:
        print(f"Erreur dans get_available_times: {e}")
        return jsonify([])

@app.route('/api/image_bounds/<model>/<parameter>/<timestamp>')
def get_image_bounds(model, parameter, timestamp):
    """Récupère les coordonnées géographiques de la Côte d'Ivoire"""
    return jsonify(COTE_IVOIRE_BOUNDS)

@app.route('/api/legend/<parameter>')
def get_parameter_legend(parameter):
    """Génère les données de légende pour un paramètre"""
    try:
        parameters_data = get_parameters().get_json()
        
        if parameter not in parameters_data:
            return jsonify({'error': 'Paramètre non reconnu'}), 400
        
        param_config = parameters_data[parameter]
        
        legend_data = {
            'parameter': parameter,
            'name': param_config['name'],
            'unit': param_config['unit'],
            'colors': param_config['colors'],
            'levels': param_config['levels'],
            'min_value': param_config['min_value'],
            'max_value': param_config['max_value']
        }
        
        return jsonify(legend_data)
        
    except Exception as e:
        print(f"Erreur dans get_parameter_legend: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cities_data')
def get_cities_data():
    """Récupère la liste des villes de Côte d'Ivoire"""
    cities = [
        {'name': 'Abidjan', 'lat': 5.345, 'lon': -4.024, 'type': 'economic_capital'},
        {'name': 'Yamoussoukro', 'lat': 6.817, 'lon': -5.283, 'type': 'political_capital'},
        {'name': 'Bouaké', 'lat': 7.687, 'lon': -5.033, 'type': 'major_city'},
        {'name': 'Korhogo', 'lat': 9.458, 'lon': -5.629, 'type': 'major_city'},
        {'name': 'Daloa', 'lat': 6.878, 'lon': -6.450, 'type': 'major_city'},
        {'name': 'San-Pédro', 'lat': 4.745, 'lon': -6.636, 'type': 'port_city'},
        {'name': 'Man', 'lat': 7.404, 'lon': -7.554, 'type': 'major_city'},
        {'name': 'Gagnoa', 'lat': 6.132, 'lon': -5.933, 'type': 'major_city'}
    ]
    
    return jsonify({
        'cities': cities,
        'country': 'Côte d\'Ivoire',
        'bounds': COTE_IVOIRE_BOUNDS
    })

@app.route('/api/comparison_data', methods=['POST'])
def get_comparison_data():
    """Récupère les données de comparaison simulées"""
    try:
        data = request.json
        parameter = data.get('parameter', 'temperature')
        timestamp_str = data.get('timestamp')
        cities = data.get('cities', ['Abidjan'])
        
        # Générer des données de comparaison simulées
        comparison_data = {
            'parameter': parameter,
            'timestamp': timestamp_str,
            'data_points': [],
            'statistics': {}
        }
        
        # Données simulées pour chaque ville
        for city in cities:
            if parameter == 'temperature':
                model_a_value = np.random.normal(26, 3)
                model_b_value = model_a_value + np.random.normal(0, 1.5)
                observed_value = model_a_value + np.random.normal(0, 1)
            else:
                model_a_value = np.random.uniform(0, 20)
                model_b_value = model_a_value + np.random.normal(0, 2)
                observed_value = model_a_value + np.random.normal(0, 1)
            
            data_point = {
                'city': city,
                'latitude': 5.345 if city == 'Abidjan' else 6.817,
                'longitude': -4.024 if city == 'Abidjan' else -5.283,
                'model_a_value': round(model_a_value, 2),
                'model_b_value': round(model_b_value, 2),
                'observed_value': round(observed_value, 2),
                'bias_a': round(model_a_value - observed_value, 2),
                'bias_b': round(model_b_value - observed_value, 2)
            }
            comparison_data['data_points'].append(data_point)
        
        # Calculer les statistiques globales
        if comparison_data['data_points']:
            biases_a = [dp['bias_a'] for dp in comparison_data['data_points']]
            biases_b = [dp['bias_b'] for dp in comparison_data['data_points']]
            
            comparison_data['statistics'] = {
                'mean_bias_a': round(np.mean(biases_a), 3),
                'mean_bias_b': round(np.mean(biases_b), 3),
                'rmse_a': round(np.sqrt(np.mean([b**2 for b in biases_a])), 3),
                'rmse_b': round(np.sqrt(np.mean([b**2 for b in biases_b])), 3),
                'n_points': len(comparison_data['data_points'])
            }
        
        return jsonify(comparison_data)
        
    except Exception as e:
        print(f"Erreur dans get_comparison_data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/auto_update_status')
def get_auto_update_status():
    """Vérifie le statut de mise à jour"""
    try:
        current_time = datetime.now()
        
        # Calculer la prochaine mise à jour (toutes les 3h)
        hours_since_midnight = current_time.hour
        next_update_hour = ((hours_since_midnight // 3) + 1) * 3
        
        if next_update_hour >= 24:
            next_update = current_time.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        else:
            next_update = current_time.replace(hour=next_update_hour, minute=0, second=0, microsecond=0)
        
        time_until_update = (next_update - current_time).total_seconds()
        
        return jsonify({
            'next_update': next_update.isoformat(),
            'seconds_until_update': int(time_until_update),
            'update_available': time_until_update <= 300,
            'current_time': current_time.isoformat()
        })
        
    except Exception as e:
        print(f"Erreur dans get_auto_update_status: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Créer les répertoires nécessaires
    required_dirs = [
        'static/images/model_a/temperature',
        'static/images/model_a/precipitation', 
        'static/images/model_a/wind',
        'static/images/model_a/pressure',
        'static/images/model_b/temperature',
        'static/images/model_b/precipitation',
        'static/images/model_b/wind',
        'static/images/model_b/pressure',
        'static'
    ]
    
    for directory in required_dirs:
        os.makedirs(directory, exist_ok=True)
        print(f"Dossier créé/vérifié: {directory}")
    
    print("🚀 Lancement de l'application Flask...")
    print("📍 URL: http://localhost:5000")
    print("🇨🇮 Zone d'intérêt: Côte d'Ivoire")
    
    # Lancer l'application
    app.run(debug=True, host='0.0.0.0', port=5000)