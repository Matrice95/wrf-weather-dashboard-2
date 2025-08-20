/**
 * Module JavaScript principal mis à jour pour le tableau de bord WRF - Côte d'Ivoire
 * Avec mise à jour automatique, navigation temporelle et légende horizontale
 */

class WRFDashboard {
    constructor() {
        this.mapManager = null;
        this.chartManager = null;
        this.currentModel = null;
        this.currentParameter = null;
        this.currentTimestamp = null;
        this.currentForecastInterval = 'current';
        this.availableForecasts = [];
        this.isLoading = false;
        this.updateTimer = null;
        this.animationTimer = null;
        
        this.init();
    }
    
    /**
     * Initialise le tableau de bord
     */
    async init() {
        try {
            console.log('Initialisation du tableau de bord WRF - Côte d\'Ivoire...');
            
            // Initialiser les gestionnaires
            this.mapManager = new WRFMapManager();
            this.chartManager = new WRFChartManager();
            
            // Charger les données initiales
            await this.loadInitialData();
            
            // Lier les événements
            this.bindEvents();
            
            // Initialiser la mise à jour automatique
            this.startAutoUpdate();
            
            // Charger la prévision actuelle par défaut
            await this.loadCurrentForecast();
            
            console.log('Tableau de bord initialisé avec succès');
            
        } catch (error) {
            console.error('Erreur lors de l\'initialisation:', error);
            this.showErrorMessage('Erreur lors de l\'initialisation du tableau de bord');
        }
    }
    
    /**
     * Charge les données initiales
     */
    async loadInitialData() {
        try {
            // Charger les modèles disponibles
            const modelsResponse = await fetch('/api/models');
            const models = await modelsResponse.json();
            this.populateModelSelect(models);
            
            // Charger les paramètres disponibles
            const parametersResponse = await fetch('/api/parameters');
            const parameters = await parametersResponse.json();
            this.populateParameterSelect(parameters);
            
            // Charger la timeline des prévisions
            await this.loadForecastTimeline();
            
            // Charger les villes
            const citiesResponse = await fetch('/api/cities_data');
            const citiesData = await citiesResponse.json();
            this.populateCitySelect(citiesData.cities);
            
        } catch (error) {
            console.error('Erreur lors du chargement des données initiales:', error);
        }
    }
    
    /**
     * Charge la timeline des prévisions
     */
    async loadForecastTimeline() {
        try {
            const response = await fetch('/api/forecast_timeline');
            const data = await response.json();
            
            this.availableForecasts = data.forecasts;
            this.updateForecastButtons();
            
        } catch (error) {
            console.error('Erreur lors du chargement de la timeline:', error);
        }
    }
    
    /**
     * Met à jour les boutons de prévision
     */
    updateForecastButtons() {
        const buttonsContainer = document.getElementById('forecastButtons');
        if (!buttonsContainer) return;
        
        // Garder le bouton "Actuelle" et ajouter les prévisions
        const currentBtn = buttonsContainer.querySelector('[data-interval=\"current\"]');
        if (currentBtn) {
            currentBtn.classList.remove('btn-outline-light');
            currentBtn.classList.add('btn-light');
        }
    }
    
    /**
     * Charge la prévision actuelle
     */
    async loadCurrentForecast() {
        try {
            const response = await fetch('/api/current_forecast');
            const data = await response.json();
            
            this.currentTimestamp = data.current_timestamp;
            
            // Sélectionner le premier modèle et paramètre par défaut
            if (!this.currentModel) {
                this.currentModel = 'model_a';
                document.getElementById('modelSelect').value = 'model_a';
            }
            
            if (!this.currentParameter) {
                this.currentParameter = 'temperature';
                document.getElementById('parameterSelect').value = 'temperature';
            }
            
            // Mettre à jour la carte
            await this.updateMap();
            
            // Programmer la prochaine mise à jour
            this.scheduleNextUpdate(data.next_update);
            
        } catch (error) {
            console.error('Erreur lors du chargement de la prévision actuelle:', error);
        }
    }
    
    /**
     * Démarre la mise à jour automatique
     */
    startAutoUpdate() {
        // Vérifier le statut de mise à jour toutes les minutes
        this.updateTimer = setInterval(async () => {
            await this.checkUpdateStatus();
        }, 60000); // 1 minute
        
        // Vérification initiale
        this.checkUpdateStatus();
    }
    
    /**
     * Vérifie le statut de mise à jour
     */
    async checkUpdateStatus() {
        try {
            const response = await fetch('/api/auto_update_status');
            const status = await response.json();
            
            this.updateStatusDisplay(status);
            
            if (status.update_available) {
                await this.loadCurrentForecast();
                this.showSuccessMessage('Nouvelles données météorologiques chargées');
            }
            
        } catch (error) {
            console.error('Erreur lors de la vérification des mises à jour:', error);
        }
    }
    
    /**
     * Met à jour l'affichage du statut
     */
    updateStatusDisplay(status) {
        const updateText = document.getElementById('updateText');
        if (!updateText) return;
        
        const nextUpdate = new Date(status.next_update);
        const timeUntil = Math.max(0, Math.floor(status.seconds_until_update / 60));
        
        if (status.update_available) {
            updateText.textContent = 'Nouvelles données disponibles...';
            updateText.parentElement.className = 'alert alert-success alert-sm';
        } else if (timeUntil <= 5) {
            updateText.textContent = `Mise à jour dans ${timeUntil} min`;
            updateText.parentElement.className = 'alert alert-warning alert-sm';
        } else {
            updateText.textContent = `Prochaine mise à jour: ${nextUpdate.toLocaleTimeString()}`;
            updateText.parentElement.className = 'alert alert-info alert-sm';
        }
    }
    
    /**
     * Programme la prochaine mise à jour
     */
    scheduleNextUpdate(nextUpdateTime) {
        const nextUpdate = new Date(nextUpdateTime);
        const now = new Date();
        const timeUntilUpdate = nextUpdate.getTime() - now.getTime();
        
        if (timeUntilUpdate > 0) {
            setTimeout(() => {
                this.loadCurrentForecast();
            }, timeUntilUpdate);
        }
    }
    
    /**
     * Remplit le sélecteur de modèles
     */
    populateModelSelect(models) {
        const select = document.getElementById('modelSelect');
        if (!select) return;
        
        // Vider les options existantes (garder la première)
        while (select.children.length > 1) {
            select.removeChild(select.lastChild);
        }
        
        // Ajouter les modèles
        Object.keys(models).forEach(modelKey => {
            const model = models[modelKey];
            const option = document.createElement('option');
            option.value = modelKey;
            option.textContent = model.name;
            select.appendChild(option);
        });
        
        // Ajouter l'option de comparaison
        const compareOption = document.createElement('option');
        compareOption.value = 'compare';
        compareOption.textContent = 'Comparaison des modèles';
        select.appendChild(compareOption);
    }
    
    /**
     * Remplit le sélecteur de paramètres
     */
    populateParameterSelect(parameters) {
        const select = document.getElementById('parameterSelect');
        if (!select) return;
        
        // Vider les options existantes (garder la première)
        while (select.children.length > 1) {
            select.removeChild(select.lastChild);
        }
        
        // Ajouter les paramètres
        Object.keys(parameters).forEach(paramKey => {
            const param = parameters[paramKey];
            const option = document.createElement('option');
            option.value = paramKey;
            option.textContent = `${param.name} (${param.unit})`;
            select.appendChild(option);
        });
    }
    
    /**
     * Remplit le sélecteur de villes
     */
    populateCitySelect(cities) {
        const select = document.getElementById('citySelect');
        if (!select) return;
        
        cities.forEach(city => {
            const option = document.createElement('option');
            option.value = city.name;
            option.textContent = city.name;
            if (city.name === 'Abidjan') {
                option.selected = true; // Abidjan sélectionnée par défaut
            }
            select.appendChild(option);
        });
    }
    
    /**
     * Lie tous les événements de l'interface
     */
    bindEvents() {
        // Sélecteur de modèle
        const modelSelect = document.getElementById('modelSelect');
        if (modelSelect) {
            modelSelect.addEventListener('change', (e) => {
                this.onModelChange(e.target.value);
            });
        }
        
        // Sélecteur de paramètre
        const parameterSelect = document.getElementById('parameterSelect');
        if (parameterSelect) {
            parameterSelect.addEventListener('change', (e) => {
                this.onParameterChange(e.target.value);
            });
        }
        
        // Boutons de prévision temporelle
        const forecastButtons = document.querySelectorAll('.forecast-btn');
        forecastButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.onForecastIntervalChange(e.target.dataset.interval);
            });
        });
        
        // Contrôles d'animation
        this.bindAnimationControls();
        
        // Boutons d'action
        this.bindActionButtons();
    }
    
    /**
     * Lie les contrôles d'animation
     */
    bindAnimationControls() {
        const playBtn = document.getElementById('playBtn');
        const pauseBtn = document.getElementById('pauseBtn');
        const stopBtn = document.getElementById('stopBtn');
        
        if (playBtn) {
            playBtn.addEventListener('click', () => {
                this.startForecastAnimation();
            });
        }
        
        if (pauseBtn) {
            pauseBtn.addEventListener('click', () => {
                this.pauseForecastAnimation();
            });
        }
        
        if (stopBtn) {
            stopBtn.addEventListener('click', () => {
                this.stopForecastAnimation();
            });
        }
    }
    
    /**
     * Lie les boutons d'action
     */
    bindActionButtons() {
        const updateBtn = document.getElementById('updateMapBtn');
        const exportBtn = document.getElementById('exportBtn');
        const biasBtn = document.getElementById('biasAnalysisBtn');
        
        if (updateBtn) {
            updateBtn.addEventListener('click', () => {
                this.updateMap();
            });
        }
        
        if (exportBtn) {
            exportBtn.addEventListener('click', () => {
                this.exportData();
            });
        }
        
        if (biasBtn) {
            biasBtn.addEventListener('click', () => {
                this.showComparisonAnalysis();
            });
        }
    }
    
    /**
     * Gestionnaire de changement de modèle
     */
    async onModelChange(modelValue) {
        this.currentModel = modelValue;
        
        if (modelValue === 'compare') {
            this.enableComparisonMode();
        } else {
            this.disableComparisonMode();
        }
        
        await this.updateMap();
    }
    
    /**
     * Gestionnaire de changement de paramètre
     */
    async onParameterChange(parameterValue) {
        this.currentParameter = parameterValue;
        await this.updateMap();
    }
    
    /**
     * Gestionnaire de changement d'intervalle de prévision
     */
    async onForecastIntervalChange(interval) {
        // Mettre à jour l'apparence des boutons
        document.querySelectorAll('.forecast-btn').forEach(btn => {
            btn.classList.remove('btn-light');
            btn.classList.add('btn-outline-light');
        });
        
        const selectedBtn = document.querySelector(`[data-interval=\"${interval}\"]`);
        if (selectedBtn) {
            selectedBtn.classList.remove('btn-outline-light');
            selectedBtn.classList.add('btn-light');
        }
        
        this.currentForecastInterval = interval;
        
        if (interval === 'current') {
            await this.loadCurrentForecast();
        } else {
            // Trouver le timestamp correspondant
            const forecast = this.availableForecasts.find(f => f.interval_hours.toString() === interval);
            if (forecast) {
                this.currentTimestamp = forecast.timestamp;
                await this.updateMap();
            }
        }
    }
    
    /**
     * Met à jour la carte
     */
    async updateMap() {
        if (!this.currentModel || !this.currentParameter || !this.currentTimestamp) {
            this.showWarningMessage('Veuillez sélectionner un modèle et un paramètre');
            return;
        }
        
        try {
            this.setLoading(true);
            
            if (this.currentModel === 'compare') {
                await this.updateComparisonMap();
            } else {
                await this.updateSingleModelMap();
            }
            
            // Mettre à jour les graphiques
            await this.updateCharts();
            
        } catch (error) {
            console.error('Erreur lors de la mise à jour de la carte:', error);
            this.showErrorMessage('Erreur lors de la mise à jour de la carte');
        } finally {
            this.setLoading(false);
        }
    }
    
    /**
     * Met à jour la carte pour un seul modèle
     */
    async updateSingleModelMap() {
        const opacitySlider = document.getElementById('opacitySlider');
        const opacity = opacitySlider ? parseFloat(opacitySlider.value) : 0.7;
        
        await this.mapManager.addWRFOverlay(
            this.currentModel,
            this.currentParameter,
            this.currentTimestamp,
            opacity
        );
    }
    
    /**
     * Met à jour la carte en mode comparaison
     */
    async updateComparisonMap() {
        // Afficher model_a par défaut en mode comparaison
        await this.mapManager.addWRFOverlay(
            'model_a',
            this.currentParameter,
            this.currentTimestamp,
            0.7
        );
        
        // Charger les données de comparaison
        await this.loadComparisonData();
    }
    
    /**
     * Charge les données de comparaison depuis Excel
     */
    async loadComparisonData() {
        try {
            const selectedCities = Array.from(document.getElementById('citySelect').selectedOptions)
                .map(option => option.value);
            
            const response = await fetch('/api/comparison_data', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    parameter: this.currentParameter,
                    timestamp: this.currentTimestamp,
                    cities: selectedCities
                })
            });
            
            const comparisonData = await response.json();
            
            if (comparisonData.error) {
                console.warn('Erreur lors du chargement des données de comparaison:', comparisonData.error);
                return;
            }
            
            // Mettre à jour les graphiques de comparaison
            await this.chartManager.updateComparisonChart(comparisonData);
            
            // Mettre à jour les statistiques
            this.updateBiasStats(comparisonData.statistics);
            
        } catch (error) {
            console.error('Erreur lors du chargement des données de comparaison:', error);
        }
    }
    
    /**
     * Met à jour les graphiques
     */
    async updateCharts() {
        if (!this.chartManager) return;
        
        // Mettre à jour le graphique de timeline
        await this.chartManager.updateTimelineChart(
            this.currentModel,
            this.currentParameter,
            this.availableForecasts.map(f => f.timestamp),
            this.currentTimestamp
        );
    }
    
    /**
     * Démarre l'animation des prévisions
     */
    async startForecastAnimation() {
        if (!this.currentModel || !this.currentParameter || this.currentModel === 'compare') {
            this.showWarningMessage('Animation non disponible en mode comparaison');
            return;
        }
        
        const forecastTimestamps = this.availableForecasts.map(f => f.timestamp);
        if (forecastTimestamps.length > 0) {
            await this.mapManager.startForecastAnimation(
                forecastTimestamps,
                this.currentModel,
                this.currentParameter,
                2000 // 2 secondes par frame
            );
        }
    }
    
    /**
     * Met en pause l'animation
     */
    pauseForecastAnimation() {
        this.mapManager.stopForecastAnimation();
    }
    
    /**
     * Arrête l'animation
     */
    stopForecastAnimation() {
        this.mapManager.stopForecastAnimation();
    }
    
    /**
     * Active le mode comparaison
     */
    enableComparisonMode() {
        // Masquer les contrôles d'animation
        const animationControls = document.querySelector('.mt-2');
        if (animationControls && animationControls.querySelector('#playBtn')) {
            animationControls.style.display = 'none';
        }
        
        // Afficher les contrôles de comparaison
        const citySelect = document.getElementById('citySelect').parentElement;
        if (citySelect) {
            citySelect.style.display = 'block';
        }
    }
    
    /**
     * Désactive le mode comparaison
     */
    disableComparisonMode() {
        // Afficher les contrôles d'animation
        const animationControls = document.querySelector('.mt-2');
        if (animationControls && animationControls.querySelector('#playBtn')) {
            animationControls.style.display = 'block';
        }
    }
    
    /**
     * Affiche l'analyse comparative détaillée
     */
    async showComparisonAnalysis() {
        try {
            if (this.currentModel !== 'compare') {
                this.showWarningMessage('Veuillez sélectionner le mode comparaison');
                return;
            }
            
            await this.loadComparisonData();
            
            // Afficher le modal
            const modal = new bootstrap.Modal(document.getElementById('comparisonModal'));
            modal.show();
            
        } catch (error) {
            console.error('Erreur lors de l\'analyse comparative:', error);
            this.showErrorMessage('Erreur lors de l\'analyse comparative');
        }
    }
    
    /**
     * Met à jour les statistiques de biais
     */
    updateBiasStats(statistics) {
        const statsElement = document.getElementById('biasStats');
        if (!statsElement || !statistics) return;
        
        const html = `
            <div class="row text-center small">
                <div class="col-3">
                    <div class="stat-item">
                        <div class="stat-label">Biais A</div>
                        <div class="stat-value ${statistics.mean_bias_a > 0 ? 'positive' : 'negative'}">
                            ${statistics.mean_bias_a?.toFixed(2) || 'N/A'}
                        </div>
                    </div>
                </div>
                <div class="col-3">
                    <div class="stat-item">
                        <div class="stat-label">Biais B</div>
                        <div class="stat-value ${statistics.mean_bias_b > 0 ? 'positive' : 'negative'}">
                            ${statistics.mean_bias_b?.toFixed(2) || 'N/A'}
                        </div>
                    </div>
                </div>
                <div class="col-3">
                    <div class="stat-item">
                        <div class="stat-label">RMSE A</div>
                        <div class="stat-value">
                            ${statistics.rmse_a?.toFixed(2) || 'N/A'}
                        </div>
                    </div>
                </div>
                <div class="col-3">
                    <div class="stat-item">
                        <div class="stat-label">RMSE B</div>
                        <div class="stat-value">
                            ${statistics.rmse_b?.toFixed(2) || 'N/A'}
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        statsElement.innerHTML = html;
    }
    
    /**
     * Exporte les données
     */
    async exportData() {
        try {
            this.setLoading(true);
            
            const exportData = {
                model: this.currentModel,
                parameter: this.currentParameter,
                timestamp: this.currentTimestamp,
                format: 'csv'
            };
            
            const response = await fetch('/api/export_data', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(exportData)
            });
            
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `wrf_cote_ivoire_${this.currentParameter}_${this.currentTimestamp}.csv`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
                
                this.showSuccessMessage('Export réalisé avec succès');
            } else {
                throw new Error('Erreur lors de l\'export');
            }
            
        } catch (error) {
            console.error('Erreur lors de l\'export:', error);
            this.showErrorMessage('Erreur lors de l\'export des données');
        } finally {
            this.setLoading(false);
        }
    }
    
    /**
     * Gère l'état de chargement
     */
    setLoading(loading) {
        this.isLoading = loading;
        const indicator = document.getElementById('loadingIndicator');
        
        if (indicator) {
            if (loading) {
                indicator.classList.remove('d-none');
            } else {
                indicator.classList.add('d-none');
            }
        }
    }
    
    /**
     * Affiche un message d'erreur
     */
    showErrorMessage(message) {
        this.showMessage(message, 'danger');
    }
    
    /**
     * Affiche un message d'avertissement
     */
    showWarningMessage(message) {
        this.showMessage(message, 'warning');
    }
    
    /**
     * Affiche un message de succès
     */
    showSuccessMessage(message) {
        this.showMessage(message, 'success');
    }
    
    /**
     * Affiche un message
     */
    showMessage(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 2000; min-width: 300px;';
        
        alertDiv.innerHTML = `
            <i class="fas fa-${this.getIconForType(type)} me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(alertDiv);
        
        setTimeout(() => {
            if (alertDiv.parentElement) {
                alertDiv.remove();
            }
        }, 5000);
    }
    
    /**
     * Retourne l'icône appropriée pour le type de message
     */
    getIconForType(type) {
        const icons = {
            'success': 'check-circle',
            'danger': 'exclamation-triangle',
            'warning': 'exclamation-circle',
            'info': 'info-circle'
        };
        return icons[type] || 'info-circle';
    }
}

// Initialiser le tableau de bord quand le DOM est prêt
document.addEventListener('DOMContentLoaded', () => {
    window.wrfDashboard = new WRFDashboard();
});

// Exporter pour utilisation dans d'autres modules
window.WRFDashboard = WRFDashboard;