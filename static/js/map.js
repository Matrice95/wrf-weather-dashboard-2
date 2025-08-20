/**
 * Module de gestion de la carte Leaflet mis à jour pour la Côte d'Ivoire
 * Avec navigation temporelle et légende horizontale
 */

class WRFMapManager {
    constructor() {
        this.map = null;
        this.currentOverlay = null;
        this.cityMarkers = [];
        this.stationMarkers = [];
        this.currentBounds = null;
        this.animationTimer = null;
        this.isAnimating = false;
        this.currentForecastIndex = 0;
        this.forecastTimestamps = [];
        
        // Configuration pour la Côte d'Ivoire
        this.coteIvoireCenter = [7.4, -5.5];
        this.defaultZoom = 7;
        
        // Domaine WRF pour la Côte d'Ivoire
        this.coteIvoireBounds = {
            north: 10.5,
            south: 4.3,
            east: -2.5,
            west: -8.5
        };
        
        // Villes principales de Côte d'Ivoire
        this.cities = [
            {name: 'Abidjan', lat: 5.345, lon: -4.024, type: 'economic_capital'},
            {name: 'Yamoussoukro', lat: 6.817, lon: -5.283, type: 'political_capital'},
            {name: 'Bouaké', lat: 7.687, lon: -5.033, type: 'major_city'},
            {name: 'Korhogo', lat: 9.458, lon: -5.629, type: 'major_city'},
            {name: 'Daloa', lat: 6.878, lon: -6.450, type: 'major_city'},
            {name: 'San-Pédro', lat: 4.745, lon: -6.636, type: 'port_city'},
            {name: 'Man', lat: 7.404, lon: -7.554, type: 'major_city'},
            {name: 'Gagnoa', lat: 6.132, lon: -5.933, type: 'major_city'}
        ];
        
        this.initializeMap();
        this.bindEvents();
    }
    
    /**
     * Initialise la carte Leaflet pour la Côte d'Ivoire
     */
    initializeMap() {
        // Créer la carte centrée sur la Côte d'Ivoire
        this.map = L.map('map', {
            center: this.coteIvoireCenter,
            zoom: this.defaultZoom,
            zoomControl: true,
            attributionControl: true,
            maxBounds: [
                [this.coteIvoireBounds.south - 1, this.coteIvoireBounds.west - 1],
                [this.coteIvoireBounds.north + 1, this.coteIvoireBounds.east + 1]
            ]
        });
        
        // Couches de base
        const baseLayers = {
            'OpenStreetMap': L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenStreetMap contributors',
                maxZoom: 18
            }).addTo(this.map),
            
            'Satellite': L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
                attribution: 'Esri, DigitalGlobe, GeoEye, Earthstar Geographics, CNES/Airbus DS',
                maxZoom: 18
            }),
            
            'Terrain': L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenTopoMap (CC-BY-SA)',
                maxZoom: 17
            })
        };
        
        L.control.layers(baseLayers).addTo(this.map);
        
        // Ajouter un contrôle d'échelle
        L.control.scale({metric: true, imperial: false}).addTo(this.map);
        
        // Ajouter les villes par défaut
        this.addCityMarkers();
        
        // Gestionnaire de clic sur la carte
        this.map.on('click', (e) => {
            this.handleMapClick(e);
        });
        
        console.log('Carte initialisée pour la Côte d\'Ivoire');
    }
    
    /**
     * Ajoute les marqueurs des villes principales
     */
    addCityMarkers() {
        this.clearCityMarkers();
        
        this.cities.forEach(city => {
            let icon, color, size;
            
            // Définir l'icône selon le type de ville
            switch(city.type) {
                case 'economic_capital':
                    icon = 'fa-building';
                    color = '#ff6b35';
                    size = 'lg';
                    break;
                case 'political_capital':
                    icon = 'fa-crown';
                    color = '#ffd23f';
                    size = 'lg';
                    break;
                case 'port_city':
                    icon = 'fa-ship';
                    color = '#06ffa5';
                    size = 'md';
                    break;
                default:
                    icon = 'fa-city';
                    color = '#4ecdc4';
                    size = 'sm';
            }
            
            const marker = L.marker([city.lat, city.lon], {
                icon: L.divIcon({
                    className: 'city-marker',
                    html: `<i class="fas ${icon} fa-${size}" style="color: ${color}; text-shadow: 1px 1px 2px rgba(0,0,0,0.7);"></i>`,
                    iconSize: [20, 20],
                    iconAnchor: [10, 10]
                })
            });
            
            marker.bindPopup(`
                <div class="city-popup">
                    <h6><i class="fas ${icon} me-2"></i>${city.name}</h6>
                    <p><strong>Coordonnées:</strong> ${city.lat.toFixed(3)}°N, ${Math.abs(city.lon).toFixed(3)}°W</p>
                    <p><strong>Type:</strong> ${this.getCityTypeLabel(city.type)}</p>
                </div>
            `);
            
            marker.addTo(this.map);
            this.cityMarkers.push(marker);
        });
    }
    
    /**
     * Retourne le libellé d'un type de ville
     */
    getCityTypeLabel(type) {
        const labels = {
            'economic_capital': 'Capitale économique',
            'political_capital': 'Capitale politique', 
            'port_city': 'Ville portuaire',
            'major_city': 'Ville importante'
        };
        return labels[type] || 'Ville';
    }
    
    /**
     * Supprime les marqueurs des villes
     */
    clearCityMarkers() {
        this.cityMarkers.forEach(marker => {
            this.map.removeLayer(marker);
        });
        this.cityMarkers = [];
    }
    
    /**
     * Gère les clics sur la carte
     */
    handleMapClick(e) {
        const lat = e.latlng.lat.toFixed(4);
        const lng = e.latlng.lng.toFixed(4);
        
        this.updateClickInfo(lat, lng);
        this.extractValueAtPoint(lat, lng);
    }
    
    /**
     * Met à jour les informations affichées lors du clic
     */
    updateClickInfo(lat, lng) {
        const clickInfoElement = document.getElementById('clickInfo');
        const contentElement = document.getElementById('clickInfoContent');
        
        if (!clickInfoElement || !contentElement) return;
        
        const currentModel = document.getElementById('modelSelect').value;
        const currentParameter = document.getElementById('parameterSelect').value;
        
        let content = `
            <div class="info-item">
                <span class="info-label">Latitude:</span>
                <span class="info-value">${lat}°N</span>
            </div>
            <div class="info-item">
                <span class="info-label">Longitude:</span>
                <span class="info-value">${Math.abs(lng)}°W</span>
            </div>
        `;
        
        if (currentModel && currentParameter) {
            content += `
                <div class="info-item">
                    <span class="info-label">Modèle:</span>
                    <span class="info-value">${currentModel.toUpperCase()}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Paramètre:</span>
                    <span class="info-value">${currentParameter}</span>
                </div>
            `;
        }
        
        contentElement.innerHTML = content;
        clickInfoElement.classList.remove('d-none');
    }
    
    /**
     * Ajoute une superposition d'image WRF sur la carte
     */
    async addWRFOverlay(model, parameter, timestamp, opacity = 0.7) {
        try {
            // Supprimer l'overlay précédent
            if (this.currentOverlay) {
                this.map.removeLayer(this.currentOverlay);
            }
            
            // Construire l'URL de l'image
            const imageUrl = `/api/image/${model}/${parameter}/${timestamp}`;
            
            // Utiliser les coordonnées de la Côte d'Ivoire
            const bounds = this.coteIvoireBounds;
            
            // Créer la superposition d'image
            this.currentOverlay = L.imageOverlay(imageUrl, [
                [bounds.south, bounds.west],
                [bounds.north, bounds.east]
            ], {
                opacity: opacity,
                alt: `WRF ${model} ${parameter} - Côte d'Ivoire`,
                interactive: false
            });
            
            // Ajouter à la carte
            this.currentOverlay.addTo(this.map);
            
            // Mettre à jour la légende horizontale
            await this.updateHorizontalLegend(parameter);
            
            // Stocker les limites actuelles
            this.currentBounds = bounds;
            
            console.log(`Overlay ajouté: ${model} - ${parameter} - ${timestamp} (Côte d'Ivoire)`);
            
        } catch (error) {
            console.error('Erreur lors de l\'ajout de l\'overlay:', error);
            this.showErrorMessage('Erreur lors du chargement de l\'image météorologique');
        }
    }
    
    /**
     * Met à jour la légende horizontale
     */
    async updateHorizontalLegend(parameter) {
        try {
            const response = await fetch(`/api/legend/${parameter}`);
            const legendData = await response.json();
            
            if (legendData.error) {
                console.warn('Erreur lors du chargement de la légende:', legendData.error);
                return;
            }
            
            // Éléments de la légende
            const titleElement = document.getElementById('legendTitle');
            const barElement = document.getElementById('legendBar');
            const labelsElement = document.getElementById('legendLabels');
            
            if (!titleElement || !barElement || !labelsElement) return;
            
            // Mettre à jour le titre
            titleElement.textContent = `${legendData.name} (${legendData.unit})`;
            
            // Créer la barre de couleurs
            const colors = legendData.colors;
            const levels = legendData.levels;
            
            let barHTML = '';
            colors.forEach((color, index) => {
                const width = 100 / colors.length;
                barHTML += `<div class="legend-segment" style="background-color: ${color}; width: ${width}%; height: 20px; display: inline-block; border-right: 1px solid #ccc;"></div>`;
            });
            
            barElement.innerHTML = barHTML;
            barElement.style.width = '300px';
            barElement.style.border = '1px solid #333';
            barElement.style.display = 'inline-block';
            
            // Créer les étiquettes
            let labelsHTML = '<div class="d-flex justify-content-between" style="width: 300px;">';
            levels.forEach((level, index) => {
                if (index % 2 === 0 || index === levels.length - 1) { // Afficher une étiquette sur deux pour éviter l'encombrement
                    labelsHTML += `<small>${level}</small>`;
                } else {
                    labelsHTML += `<small></small>`;
                }
            });
            labelsHTML += '</div>';
            
            labelsElement.innerHTML = labelsHTML;
            
        } catch (error) {
            console.error('Erreur lors de la mise à jour de la légende:', error);
        }
    }
    
    /**
     * Démarre l'animation des prévisions
     */
    async startForecastAnimation(forecastTimestamps, model, parameter, interval = 2000) {
        if (this.isAnimating || !forecastTimestamps || forecastTimestamps.length === 0) return;
        
        this.isAnimating = true;
        this.forecastTimestamps = forecastTimestamps;
        this.currentForecastIndex = 0;
        
        // Mettre à jour les boutons de contrôle
        this.updateAnimationControls(true);
        
        this.animationTimer = setInterval(async () => {
            if (this.currentForecastIndex >= this.forecastTimestamps.length) {
                this.stopForecastAnimation();
                return;
            }
            
            const timestamp = this.forecastTimestamps[this.currentForecastIndex];
            await this.addWRFOverlay(model, parameter, timestamp);
            
            // Mettre à jour l'indicateur de progression
            this.updateAnimationProgress();
            
            this.currentForecastIndex++;
            
        }, interval);
        
        console.log('Animation des prévisions démarrée');
    }
    
    /**
     * Arrête l'animation des prévisions
     */
    stopForecastAnimation() {
        if (this.animationTimer) {
            clearInterval(this.animationTimer);
            this.animationTimer = null;
        }
        this.isAnimating = false;
        this.currentForecastIndex = 0;
        
        // Mettre à jour les boutons de contrôle
        this.updateAnimationControls(false);
        
        console.log('Animation des prévisions arrêtée');
    }
    
    /**
     * Met à jour les contrôles d'animation
     */
    updateAnimationControls(isAnimating) {
        const playBtn = document.getElementById('playBtn');
        const pauseBtn = document.getElementById('pauseBtn');
        const stopBtn = document.getElementById('stopBtn');
        
        if (playBtn) playBtn.disabled = isAnimating;
        if (pauseBtn) pauseBtn.disabled = !isAnimating;
        if (stopBtn) stopBtn.disabled = !isAnimating;
    }
    
    /**
     * Met à jour l'indicateur de progression de l'animation
     */
    updateAnimationProgress() {
        const progress = ((this.currentForecastIndex + 1) / this.forecastTimestamps.length) * 100;
        
        // Créer ou mettre à jour la barre de progression
        let progressBar = document.getElementById('animationProgress');
        if (!progressBar) {
            progressBar = document.createElement('div');
            progressBar.id = 'animationProgress';
            progressBar.className = 'progress mt-2';
            progressBar.style.height = '4px';
            progressBar.innerHTML = '<div class="progress-bar bg-success" role="progressbar"></div>';
            
            // Ajouter après les boutons de contrôle
            const controlsContainer = document.querySelector('.forecast-buttons').parentNode;
            controlsContainer.appendChild(progressBar);
        }
        
        const progressBarFill = progressBar.querySelector('.progress-bar');
        progressBarFill.style.width = `${progress}%`;
        
        if (progress >= 100) {
            setTimeout(() => {
                if (progressBar) {
                    progressBar.remove();
                }
            }, 1000);
        }
    }
    
    /**
     * Centre la carte sur la Côte d'Ivoire
     */
    focusOnCoteIvoire() {
        const bounds = L.latLngBounds(
            [this.coteIvoireBounds.south, this.coteIvoireBounds.west],
            [this.coteIvoireBounds.north, this.coteIvoireBounds.east]
        );
        this.map.fitBounds(bounds, {padding: [20, 20]});
    }
    
    /**
     * Change l'opacité de l'overlay actuel
     */
    setOverlayOpacity(opacity) {
        if (this.currentOverlay) {
            this.currentOverlay.setOpacity(opacity);
        }
    }
    
    /**
     * Affiche/masque les marqueurs des villes
     */
    toggleCityMarkers(show) {
        if (show) {
            this.addCityMarkers();
        } else {
            this.clearCityMarkers();
        }
    }
    
    /**
     * Affiche un message d'erreur
     */
    showErrorMessage(message) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'alert alert-danger position-fixed';
        errorDiv.style.cssText = 'top: 20px; right: 20px; z-index: 2000; min-width: 300px;';
        errorDiv.innerHTML = `
            <i class="fas fa-exclamation-triangle me-2"></i>
            ${message}
            <button type="button" class="btn-close" onclick="this.parentElement.remove()"></button>
        `;
        
        document.body.appendChild(errorDiv);
        
        setTimeout(() => {
            if (errorDiv.parentElement) {
                errorDiv.remove();
            }
        }, 5000);
    }
    
    /**
     * Lie les événements aux éléments de l'interface
     */
    bindEvents() {
        // Gestionnaire pour le contrôle d'opacité
        const opacitySlider = document.getElementById('opacitySlider');
        const opacityValue = document.getElementById('opacityValue');
        
        if (opacitySlider && opacityValue) {
            opacitySlider.addEventListener('input', (e) => {
                const opacity = parseFloat(e.target.value);
                opacityValue.textContent = opacity;
                this.setOverlayOpacity(opacity);
            });
        }
        
        // Gestionnaire pour l'affichage des villes
        const showCities = document.getElementById('showCities');
        if (showCities) {
            showCities.addEventListener('change', (e) => {
                this.toggleCityMarkers(e.target.checked);
            });
        }
        
        // Gestionnaire pour l'affichage des stations
        const showStations = document.getElementById('showStations');
        if (showStations) {
            showStations.addEventListener('change', (e) => {
                // À implémenter selon vos besoins
                console.log('Toggle stations:', e.target.checked);
            });
        }
    }
}

// Exporter la classe pour utilisation dans d'autres modules
window.WRFMapManager = WRFMapManager;