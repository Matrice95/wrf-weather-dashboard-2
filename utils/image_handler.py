"""
Module de gestion des images pour le tableau de bord WRF
"""

import os
import io
import base64
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as colors
from datetime import datetime

class ImageHandler:
    def __init__(self):
        self.placeholder_dir = 'static/images/placeholders'
        self.temp_dir = 'static/images/temp'
        self.output_dir = 'static/images'
        
        # Créer les répertoires nécessaires
        os.makedirs(self.placeholder_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
        
        # Configuration des couleurs pour les paramètres
        self.parameter_colors = {
            'temperature': {
                'colors': ['#000080', '#0000FF', '#00FFFF', '#00FF00', '#FFFF00', '#FF8000', '#FF0000', '#800000'],
                'levels': [-20, -10, 0, 10, 20, 30, 40, 50]
            },
            'precipitation': {
                'colors': ['#FFFFFF', '#E0E0FF', '#C0C0FF', '#8080FF', '#4040FF', '#0000FF', '#0000C0', '#000080'],
                'levels': [0, 0.5, 1, 2, 5, 10, 20, 50]
            },
            'wind': {
                'colors': ['#CCCCCC', '#B3CCB3', '#99CC99', '#66CC66', '#33CC33', '#00CC00', '#009900', '#006600'],
                'levels': [0, 2, 5, 8, 12, 18, 25, 35]
            },
            'pressure': {
                'colors': ['#800080', '#A040A0', '#C080C0', '#E0C0E0', '#FFFFCC', '#FFCC80', '#FF8040', '#FF4000'],
                'levels': [960, 980, 990, 1000, 1010, 1020, 1030, 1050]
            }
        }
    
    def create_placeholder(self, model, parameter, timestamp):
        """
        Crée une image placeholder si l'image WRF n'existe pas
        """
        try:
            # Taille standard pour les images WRF
            width, height = 800, 600
            
            # Créer une image avec un fond semi-transparent
            img = Image.new('RGBA', (width, height), (255, 255, 255, 100))
            draw = ImageDraw.Draw(img)
            
            # Couleur de fond selon le paramètre
            bg_color = self.get_parameter_background(parameter)
            
            # Dessiner un fond avec gradient
            for y in range(height):
                alpha = int(50 + (y / height) * 50)
                line_color = (*bg_color, alpha)
                draw.line([(0, y), (width, y)], fill=line_color)
            
            # Ajouter du texte informatif
            try:
                # Essayer de charger une police système
                font_large = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
                font_medium = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
                font_small = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 12)
            except:
                # Police par défaut si aucune n'est trouvée
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Texte principal
            main_text = "DONNÉES NON DISPONIBLES"
            bbox = draw.textbbox((0, 0), main_text, font=font_large)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (width - text_width) // 2
            y = height // 2 - 80
            
            # Ombre du texte
            draw.text((x+2, y+2), main_text, fill=(0, 0, 0, 150), font=font_large)
            # Texte principal
            draw.text((x, y), main_text, fill=(255, 255, 255, 255), font=font_large)
            
            # Informations détaillées
            details = [
                f"Modèle: {model.upper()}",
                f"Paramètre: {parameter}",
                f"Timestamp: {timestamp}",
                "",
                "Vérifiez que le fichier PNG existe dans:",
                f"static/images/{model}/{parameter}/{timestamp}.png"
            ]
            
            y_offset = y + 50
            for detail in details:
                if detail:  # Ignorer les lignes vides
                    bbox = draw.textbbox((0, 0), detail, font=font_medium)
                    text_width = bbox[2] - bbox[0]
                    x_detail = (width - text_width) // 2
                    
                    # Ombre
                    draw.text((x_detail+1, y_offset+1), detail, fill=(0, 0, 0, 100), font=font_medium)
                    # Texte
                    draw.text((x_detail, y_offset), detail, fill=(200, 200, 200, 255), font=font_medium)
                
                y_offset += 25
            
            # Ajouter une bordure
            border_color = (100, 100, 100, 200)
            draw.rectangle([(0, 0), (width-1, height-1)], outline=border_color, width=3)
            
            # Ajouter des éléments décoratifs (grille simulée)
            self.add_decorative_grid(draw, width, height, parameter)
            
            # Sauvegarder le placeholder
            placeholder_path = os.path.join(
                self.placeholder_dir, 
                f"{model}_{parameter}_{timestamp}.png"
            )
            img.save(placeholder_path, 'PNG')
            
            print(f"Placeholder créé: {placeholder_path}")
            return placeholder_path
            
        except Exception as e:
            print(f"Erreur lors de la création du placeholder: {e}")
            # Créer un placeholder minimal en cas d'erreur
            return self.create_minimal_placeholder(model, parameter, timestamp)
    
    def create_minimal_placeholder(self, model, parameter, timestamp):
        """
        Crée un placeholder minimal en cas d'erreur
        """
        try:
            img = Image.new('RGBA', (400, 300), (200, 200, 200, 128))
            draw = ImageDraw.Draw(img)
            
            text = f"{model} - {parameter}\nNon disponible"
            bbox = draw.textbbox((0, 0), text)
            x = (400 - (bbox[2] - bbox[0])) // 2
            y = (300 - (bbox[3] - bbox[1])) // 2
            
            draw.text((x, y), text, fill=(0, 0, 0, 255))
            
            placeholder_path = os.path.join(
                self.placeholder_dir, 
                f"minimal_{model}_{parameter}_{timestamp}.png"
            )
            img.save(placeholder_path, 'PNG')
            
            return placeholder_path
            
        except Exception as e:
            print(f"Erreur lors de la création du placeholder minimal: {e}")
            return None
    
    def get_parameter_background(self, parameter):
        """
        Retourne une couleur de fond appropriée selon le paramètre
        """
        colors = {
            'temperature': (255, 150, 100),  # Orange chaud
            'precipitation': (100, 150, 255),  # Bleu
            'wind': (150, 255, 150),  # Vert
            'pressure': (200, 150, 255)  # Violet
        }
        return colors.get(parameter, (150, 150, 150))
    
    def add_decorative_grid(self, draw, width, height, parameter):
        """
        Ajoute une grille décorative au placeholder
        """
        try:
            grid_color = (255, 255, 255, 30)
            
            # Lignes verticales
            for x in range(0, width, 50):
                draw.line([(x, 0), (x, height)], fill=grid_color, width=1)
            
            # Lignes horizontales
            for y in range(0, height, 50):
                draw.line([(0, y), (width, y)], fill=grid_color, width=1)
            
            # Ajouter quelques "contours" simulés
            self.add_simulated_contours(draw, width, height, parameter)
            
        except Exception as e:
            print(f"Erreur lors de l'ajout de la grille: {e}")
    
    def add_simulated_contours(self, draw, width, height, parameter):
        """
        Ajoute des contours simulés pour donner un aspect météorologique
        """
        try:
            contour_color = (255, 255, 255, 60)
            
            # Créer quelques ellipses pour simuler des contours
            for i in range(3):
                center_x = width // 4 + i * width // 4
                center_y = height // 3 + (i % 2) * height // 3
                
                # Ellipse de différentes tailles
                radius_x = 80 + i * 20
                radius_y = 60 + i * 15
                
                bbox = [
                    center_x - radius_x, center_y - radius_y,
                    center_x + radius_x, center_y + radius_y
                ]
                
                draw.ellipse(bbox, outline=contour_color, width=2)
                
        except Exception as e:
            print(f"Erreur lors de l'ajout des contours: {e}")
    
    def optimize_image(self, image_path, output_path=None, quality=85, max_size=(1200, 900)):
        """
        Optimise une image PNG pour le web
        """
        try:
            if output_path is None:
                output_path = image_path
            
            with Image.open(image_path) as img:
                # Redimensionner si nécessaire
                if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Optimiser la transparence
                if img.mode in ('RGBA', 'LA'):
                    # Convertir les pixels presque transparents en totalement transparents
                    img = self.optimize_transparency(img)
                
                # Sauvegarder avec compression
                img.save(output_path, 'PNG', optimize=True)
                
            print(f"Image optimisée: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"Erreur lors de l'optimisation de l'image: {e}")
            return image_path
    
    def optimize_transparency(self, img):
        """
        Optimise la transparence d'une image
        """
        try:
            if img.mode != 'RGBA':
                return img
            
            # Convertir en array numpy pour traitement
            data = np.array(img)
            
            # Pixels avec alpha < 50 deviennent totalement transparents
            data[data[:, :, 3] < 50, 3] = 0
            
            # Pixels avec alpha > 200 deviennent opaques
            data[data[:, :, 3] > 200, 3] = 255
            
            return Image.fromarray(data, 'RGBA')
            
        except Exception as e:
            print(f"Erreur lors de l'optimisation de la transparence: {e}")
            return img
    
    def create_legend_image(self, parameter, colormap=None, levels=None):
        """
        Crée une image de légende pour un paramètre donné
        """
        try:
            # Configuration du paramètre
            config = self.parameter_colors.get(parameter, {})
            colors_list = config.get('colors', ['#000000', '#FFFFFF'])
            levels_list = config.get('levels', [0, 1])
            
            if colormap:
                colors_list = colormap
            if levels:
                levels_list = levels
            
            # Dimensions de la légende
            width, height = 200, 400
            img = Image.new('RGBA', (width, height), (255, 255, 255, 240))
            draw = ImageDraw.Draw(img)
            
            # Titre
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 14)
                font_small = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 10)
            except:
                font = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Dessiner le titre
            title = parameter.capitalize()
            bbox = draw.textbbox((0, 0), title, font=font)
            title_width = bbox[2] - bbox[0]
            draw.text(((width - title_width) // 2, 10), title, fill=(0, 0, 0, 255), font=font)
            
            # Dessiner la barre de couleurs
            bar_x = 20
            bar_width = 30
            bar_y_start = 40
            bar_height = height - 80
            
            segment_height = bar_height // len(colors_list)
            
            for i, color in enumerate(colors_list):
                y = bar_y_start + i * segment_height
                
                # Convertir la couleur hexadécimale en RGB
                if isinstance(color, str) and color.startswith('#'):
                    hex_color = color.lstrip('#')
                    rgb = tuple(int(hex_color[j:j+2], 16) for j in (0, 2, 4))
                else:
                    rgb = color
                
                # Dessiner le segment de couleur
                draw.rectangle([
                    (bar_x, y),
                    (bar_x + bar_width, y + segment_height)
                ], fill=rgb, outline=(0, 0, 0, 100))
                
                # Ajouter les valeurs
                if i < len(levels_list):
                    value_text = str(levels_list[i])
                    draw.text((bar_x + bar_width + 10, y), value_text, 
                             fill=(0, 0, 0, 255), font=font_small)
            
            # Bordure
            draw.rectangle([(0, 0), (width-1, height-1)], outline=(0, 0, 0, 200), width=1)
            
            # Sauvegarder la légende
            legend_path = os.path.join(self.temp_dir, f"legend_{parameter}.png")
            img.save(legend_path, 'PNG')
            
            return legend_path
            
        except Exception as e:
            print(f"Erreur lors de la création de la légende: {e}")
            return None
    
    def create_comparison_image(self, image_path_a, image_path_b, output_path, method='side_by_side'):
        """
        Crée une image de comparaison entre deux modèles
        """
        try:
            with Image.open(image_path_a) as img_a, Image.open(image_path_b) as img_b:
                
                if method == 'side_by_side':
                    # Côte à côte
                    total_width = img_a.width + img_b.width + 20  # Espacement
                    total_height = max(img_a.height, img_b.height) + 60  # Espace pour titre
                    
                    comparison_img = Image.new('RGBA', (total_width, total_height), (255, 255, 255, 255))
                    
                    # Coller les images
                    comparison_img.paste(img_a, (0, 50))
                    comparison_img.paste(img_b, (img_a.width + 20, 50))
                    
                    # Ajouter des titres
                    draw = ImageDraw.Draw(comparison_img)
                    try:
                        font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
                    except:
                        font = ImageFont.load_default()
                    
                    draw.text((img_a.width // 2, 10), "Model A", fill=(0, 0, 0, 255), font=font)
                    draw.text((img_a.width + 20 + img_b.width // 2, 10), "Model B", fill=(0, 0, 0, 255), font=font)
                
                elif method == 'difference':
                    # Calculer la différence (nécessite des données numériques)
                    # Pour l'instant, faire un simple overlay
                    comparison_img = Image.blend(img_a.convert('RGBA'), img_b.convert('RGBA'), 0.5)
                
                else:
                    # Méthode par défaut: overlay
                    comparison_img = Image.alpha_composite(img_a.convert('RGBA'), img_b.convert('RGBA'))
                
                # Sauvegarder
                comparison_img.save(output_path, 'PNG')
                print(f"Image de comparaison créée: {output_path}")
                
                return output_path
                
        except Exception as e:
            print(f"Erreur lors de la création de l'image de comparaison: {e}")
            return None
    
    def add_timestamp_watermark(self, image_path, timestamp, output_path=None):
        """
        Ajoute un filigrane avec le timestamp sur l'image
        """
        try:
            if output_path is None:
                output_path = image_path
            
            with Image.open(image_path) as img:
                # Créer une copie pour modification
                img_copy = img.copy()
                draw = ImageDraw.Draw(img_copy)
                
                # Police pour le filigrane
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
                except:
                    font = ImageFont.load_default()
                
                # Formater le timestamp
                try:
                    dt = datetime.fromisoformat(timestamp.replace('-', ':'))
                    time_text = dt.strftime("%Y-%m-%d %H:%M UTC")
                except:
                    time_text = timestamp
                
                # Position du filigrane (coin inférieur droit)
                bbox = draw.textbbox((0, 0), time_text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                x = img.width - text_width - 10
                y = img.height - text_height - 10
                
                # Fond semi-transparent pour le texte
                padding = 5
                bg_bbox = [
                    x - padding, y - padding,
                    x + text_width + padding, y + text_height + padding
                ]
                draw.rectangle(bg_bbox, fill=(0, 0, 0, 150))
                
                # Texte du timestamp
                draw.text((x, y), time_text, fill=(255, 255, 255, 255), font=font)
                
                # Sauvegarder
                img_copy.save(output_path, 'PNG')
                print(f"Filigrane ajouté: {output_path}")
                
                return output_path
                
        except Exception as e:
            print(f"Erreur lors de l'ajout du filigrane: {e}")
            return image_path
    
    def batch_process_images(self, input_dir, output_dir, operations=['optimize']):
        """
        Traitement par lot d'images
        """
        try:
            os.makedirs(output_dir, exist_ok=True)
            processed_count = 0
            
            for root, dirs, files in os.walk(input_dir):
                for file in files:
                    if file.lower().endswith('.png'):
                        input_path = os.path.join(root, file)
                        
                        # Conserver la structure des dossiers
                        rel_path = os.path.relpath(input_path, input_dir)
                        output_path = os.path.join(output_dir, rel_path)
                        
                        # Créer le dossier de sortie si nécessaire
                        os.makedirs(os.path.dirname(output_path), exist_ok=True)
                        
                        # Appliquer les opérations
                        current_path = input_path
                        for operation in operations:
                            if operation == 'optimize':
                                current_path = self.optimize_image(current_path, output_path)
                            elif operation == 'watermark':
                                current_path = self.add_timestamp_watermark(current_path, "2024-01-01T12:00", output_path)
                        
                        processed_count += 1
            
            print(f"Traitement par lot terminé: {processed_count} images traitées")
            return processed_count
            
        except Exception as e:
            print(f"Erreur lors du traitement par lot: {e}")
            return 0
    
    def cleanup_temp_files(self, max_age_hours=24):
        """
        Nettoie les fichiers temporaires anciens
        """
        try:
            import time
            current_time = time.time()
            max_age_seconds = max_age_hours * 3600
            deleted_count = 0
            
            for root, dirs, files in os.walk(self.temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    file_age = current_time - os.path.getmtime(file_path)
                    
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        deleted_count += 1
            
            print(f"Nettoyage terminé: {deleted_count} fichiers supprimés")
            return deleted_count
            
        except Exception as e:
            print(f"Erreur lors du nettoyage: {e}")
            return 0