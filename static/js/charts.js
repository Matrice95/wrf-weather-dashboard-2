/**
 * Module de gestion des graphiques pour le tableau de bord WRF
 * Utilise Chart.js pour créer des visualisations interactives
 */

class WRFChartManager {
    constructor() {
        this.timelineChart = null;
        this.comparisonChart = null;
        this.biasChart = null;
        
        this.initializeCharts();
    }
    
    /**
     * Initialise tous les graphiques
     */
    initializeCharts() {
        this.initializeTimelineChart();
        this.initializeComparisonChart();
    }
    
    /**
     * Initialise le graphique de timeline
     */
    initializeTimelineChart() {
        const ctx = document.getElementById('timelineChart');
        if (!ctx) return;
        
        this.timelineChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Valeur moyenne',
                    data: [],
                    borderColor: '#007bff',
                    backgroundColor: 'rgba(0, 123, 255, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: 'Évolution temporelle'
                    },
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        type: 'time',
                        time: {
                            displayFormats: {
                                hour: 'HH:mm',
                                day: 'DD/MM'
                            }
                        },
                        title: {
                            display: true,
                            text: 'Temps'
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Valeur'
                        }
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                onClick: (event, elements) => {
                    if (elements.length > 0) {
                        const index = elements[0].index;
                        this.onTimelineClick(index);
                    }
                }
            }
        });
    }
    
    /**
     * Initialise le graphique de comparaison
     */
    initializeComparisonChart() {
        const ctx = document.getElementById('comparisonChart');
        if (!ctx) return;
        
        this.comparisonChart = new Chart(ctx, {
            type: 'scatter',
            data: {
                datasets: [{
                    label: 'Model A vs Model B',
                    data: [],
                    backgroundColor: 'rgba(255, 99, 132, 0.6)',
                    borderColor: 'rgba(255, 99, 132, 1)',
                    borderWidth: 1
                }, {
                    label: 'Ligne 1:1',
                    data: [],
                    type: 'line',
                    borderColor: 'rgba(0, 0, 0, 0.5)',
                    backgroundColor: 'transparent',
                    borderDash: [5, 5],
                    pointRadius: 0,
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: 'Comparaison des modèles'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                if (context.datasetIndex === 1) return null; // Masquer tooltip pour ligne 1:1
                                return `Model A: ${context.parsed.x}, Model B: ${context.parsed.y}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Model A'
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Model B'
                        }
                    }
                }
            }
        });
    }
    
    /**
     * Met à jour le graphique de timeline
     */
    async updateTimelineChart(model, parameter, timestamps, currentTimestamp) {
        try {
            if (!this.timelineChart || !timestamps || timestamps.length === 0) return;
            
            // Simuler des données de série temporelle
            const data = await this.generateTimelineData(model, parameter, timestamps);
            
            // Mettre à jour les données
            this.timelineChart.data.labels = data.labels;
            this.timelineChart.data.datasets[0].data = data.values;
            this.timelineChart.data.datasets[0].label = `${parameter} (${model})`;
            
            // Marquer le timestamp actuel
            this.highlightCurrentTime(currentTimestamp);
            
            // Mise à jour du graphique
            this.timelineChart.update();
            
        } catch (error) {
            console.error('Erreur lors de la mise à jour de la timeline:', error);
        }
    }
    
    /**
     * Met à jour le graphique de comparaison
     */
    async updateComparisonChart(modelA, modelB, parameter, timestamp) {
        try {
            if (!this.comparisonChart) return;
            
            // Récupérer les données de comparaison
            const comparisonData = await this.fetchComparisonData(modelA, modelB, parameter, timestamp);
            
            if (!comparisonData || comparisonData.error) {
                console.warn('Pas de données de comparaison disponibles');
                return;
            }
            
            // Préparer les données pour le scatter plot
            const scatterData = this.prepareScatterData(comparisonData);
            
            // Mettre à jour les données
            this.comparisonChart.data.datasets[0].data = scatterData.points;
            this.comparisonChart.data.datasets[1].data = scatterData.line;
            
            // Mettre à jour les labels
            this.comparisonChart.data.datasets[0].label = `${modelA} vs ${modelB}`;
            this.comparisonChart.options.scales.x.title.text = `${modelA} (${parameter})`;
            this.comparisonChart.options.scales.y.title.text = `${modelB} (${parameter})`;
            
            // Mise à jour du graphique
            this.comparisonChart.update();
            
            // Mettre à jour les statistiques de biais
            this.updateBiasStats(comparisonData.statistics);
            
        } catch (error) {
            console.error('Erreur lors de la mise à jour de la comparaison:', error);
        }
    }
    
    /**
     * Génère des données de timeline simulées
     */
    async generateTimelineData(model, parameter, timestamps) {
        const labels = timestamps.map(ts => new Date(ts.replace('-', ':')));
        const values = [];
        
        // Générer des valeurs selon le paramètre
        for (let i = 0; i < timestamps.length; i++) {
            let baseValue;
            
            switch (parameter) {
                case 'temperature':
                    baseValue = 15 + 10 * Math.sin(i * 0.1) + Math.random() * 4 - 2;
                    break;
                case 'precipitation':
                    baseValue = Math.max(0, Math.random() * 10);
                    break;
                case 'wind':
                    baseValue = 5 + Math.random() * 15;
                    break;
                case 'pressure':
                    baseValue = 1013 + Math.random() * 20 - 10;
                    break;
                default:
                    baseValue = Math.random() * 100;
            }
            
            values.push(parseFloat(baseValue.toFixed(2)));
        }
        
        return { labels, values };
    }
    
    /**
     * Récupère les données de comparaison depuis l'API
     */
    async fetchComparisonData(modelA, modelB, parameter, timestamp) {
        try {
            const response = await fetch('/api/compare_models', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    model_a: modelA,
                    model_b: modelB,
                    parameter: parameter,
                    timestamp: timestamp
                })
            });
            
            return await response.json();
            
        } catch (error) {
            console.error('Erreur lors de la récupération des données de comparaison:', error);
            return null;
        }
    }
    
    /**
     * Prépare les données pour le scatter plot
     */
    prepareScatterData(comparisonData) {
        const points = [];
        const line = [];
        
        // Générer des points de comparaison simulés
        const numPoints = 50;
        let minVal = Infinity;
        let maxVal = -Infinity;
        
        for (let i = 0; i < numPoints; i++) {
            // Simuler des données corrélées avec du bruit
            const baseValue = Math.random() * 50;
            const modelAValue = baseValue + (Math.random() - 0.5) * 5;
            const modelBValue = baseValue + (Math.random() - 0.5) * 5;
            
            points.push({
                x: parseFloat(modelAValue.toFixed(2)),
                y: parseFloat(modelBValue.toFixed(2))
            });
            
            minVal = Math.min(minVal, modelAValue, modelBValue);
            maxVal = Math.max(maxVal, modelAValue, modelBValue);
        }
        
        // Ligne 1:1 pour référence
        line.push({ x: minVal, y: minVal });
        line.push({ x: maxVal, y: maxVal });
        
        return { points, line };
    }
    
    /**
     * Met à jour les statistiques de biais
     */
    updateBiasStats(statistics) {
        const statsElement = document.getElementById('biasStats');
        if (!statsElement || !statistics) return;
        
        const html = `
            <div class="row text-center">
                <div class="col-3">
                    <div class="stat-item">
                        <div class="stat-label">Biais</div>
                        <div class="stat-value ${statistics.bias > 0 ? 'positive' : 'negative'}">
                            ${statistics.bias?.toFixed(3) || 'N/A'}
                        </div>
                    </div>
                </div>
                <div class="col-3">
                    <div class="stat-item">
                        <div class="stat-label">RMSE</div>
                        <div class="stat-value">
                            ${statistics.rmse?.toFixed(3) || 'N/A'}
                        </div>
                    </div>
                </div>
                <div class="col-3">
                    <div class="stat-item">
                        <div class="stat-label">Corrélation</div>
                        <div class="stat-value">
                            ${statistics.correlation?.toFixed(3) || 'N/A'}
                        </div>
                    </div>
                </div>
                <div class="col-3">
                    <div class="stat-item">
                        <div class="stat-label">MAE</div>
                        <div class="stat-value">
                            ${statistics.mae?.toFixed(3) || 'N/A'}
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        statsElement.innerHTML = html;
    }
    
    /**
     * Surligne le temps actuel sur la timeline
     */
    highlightCurrentTime(currentTimestamp) {
        if (!this.timelineChart || !currentTimestamp) return;
        
        // Trouver l'index du timestamp actuel
        const labels = this.timelineChart.data.labels;
        const currentTime = new Date(currentTimestamp.replace('-', ':'));
        
        let currentIndex = -1;
        labels.forEach((label, index) => {
            if (Math.abs(label - currentTime) < 60000) { // 1 minute de tolérance
                currentIndex = index;
            }
        });
        
        // Ajouter un point de surbrillance
        if (currentIndex >= 0) {
            if (this.timelineChart.data.datasets.length < 2) {
                this.timelineChart.data.datasets.push({
                    label: 'Temps actuel',
                    data: [],
                    backgroundColor: '#ff0000',
                    borderColor: '#ff0000',
                    pointRadius: 8,
                    showLine: false,
                    pointHoverRadius: 10
                });
            }
            
            // Mettre à jour le point de surbrillance
            this.timelineChart.data.datasets[1].data = [{
                x: labels[currentIndex],
                y: this.timelineChart.data.datasets[0].data[currentIndex]
            }];
        }
    }
    
    /**
     * Gestionnaire de clic sur la timeline
     */
    onTimelineClick(index) {
        if (window.wrfDashboard && this.timelineChart) {
            const labels = this.timelineChart.data.labels;
            if (labels[index]) {
                const selectedTime = labels[index];
                const formattedTime = selectedTime.toISOString().slice(0, 16);
                
                // Mettre à jour le sélecteur de temps
                const timeSelector = document.getElementById('timeSelector');
                if (timeSelector) {
                    timeSelector.value = formattedTime;
                    
                    // Déclencher l'événement de changement
                    timeSelector.dispatchEvent(new Event('change'));
                }
            }
        }
    }
    
    /**
     * Affiche l'analyse de biais détaillée
     */
    async showDetailedBiasAnalysis(modelA, modelB, parameter) {
        try {
            // Préparer les données pour l'analyse détaillée
            const analysisData = await this.generateBiasAnalysisData(modelA, modelB, parameter);
            
            // Créer ou mettre à jour le graphique de biais
            this.createBiasChart(analysisData);
            
            // Mettre à jour les statistiques détaillées
            this.updateDetailedBiasStats(analysisData);
            
        } catch (error) {
            console.error('Erreur lors de l\'analyse de biais détaillée:', error);
        }
    }
    
    /**
     * Affiche l'analyse de biais d'un modèle par rapport aux observations
     */
    async showModelBiasAnalysis(model, parameter) {
        try {
            // Récupérer les données d'analyse de biais
            const response = await fetch('/api/bias_analysis', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    model: model,
                    parameter: parameter,
                    time_range: this.generateTimeRange()
                })
            });
            
            const analysisData = await response.json();
            
            // Créer les graphiques d'analyse
            this.createBiasChart(analysisData);
            this.updateDetailedBiasStats(analysisData);
            
        } catch (error) {
            console.error('Erreur lors de l\'analyse de biais du modèle:', error);
        }
    }
    
    /**
     * Crée le graphique de biais dans le modal
     */
    createBiasChart(data) {
        const ctx = document.getElementById('biasChart');
        if (!ctx) return;
        
        // Détruire le graphique existant s'il existe
        if (this.biasChart) {
            this.biasChart.destroy();
        }
        
        this.biasChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Biais', 'MAE', 'RMSE', 'Corrélation'],
                datasets: [{
                    label: 'Métriques',
                    data: [
                        data.mean_bias || 0,
                        data.mean_mae || 0,
                        data.mean_rmse || 0,
                        data.mean_correlation || 0
                    ],
                    backgroundColor: [
                        'rgba(255, 99, 132, 0.8)',
                        'rgba(54, 162, 235, 0.8)',
                        'rgba(255, 205, 86, 0.8)',
                        'rgba(75, 192, 192, 0.8)'
                    ],
                    borderColor: [
                        'rgba(255, 99, 132, 1)',
                        'rgba(54, 162, 235, 1)',
                        'rgba(255, 205, 86, 1)',
                        'rgba(75, 192, 192, 1)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: 'Analyse de biais détaillée'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Valeur'
                        }
                    }
                }
            }
        });
    }
    
    /**
     * Met à jour les statistiques détaillées de biais
     */
    updateDetailedBiasStats(data) {
        const statsElement = document.getElementById('biasStatistics');
        if (!statsElement) return;
        
        const html = `
            <h6>Statistiques détaillées</h6>
            <div class="row">
                <div class="col-6">
                    <div class="stat-item">
                        <span class="stat-label">Biais moyen:</span>
                        <span class="stat-value">${data.mean_bias?.toFixed(4) || 'N/A'}</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Erreur absolue moyenne:</span>
                        <span class="stat-value">${data.mean_mae?.toFixed(4) || 'N/A'}</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">RMSE moyen:</span>
                        <span class="stat-value">${data.mean_rmse?.toFixed(4) || 'N/A'}</span>
                    </div>
                </div>
                <div class="col-6">
                    <div class="stat-item">
                        <span class="stat-label">Corrélation moyenne:</span>
                        <span class="stat-value">${data.mean_correlation?.toFixed(4) || 'N/A'}</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">R² moyen:</span>
                        <span class="stat-value">${data.mean_r_squared?.toFixed(4) || 'N/A'}</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Nombre de périodes:</span>
                        <span class="stat-value">${data.n_periods || 'N/A'}</span>
                    </div>
                </div>
            </div>
        `;
        
        statsElement.innerHTML = html;
    }
    
    /**
     * Génère des données d'analyse de biais simulées
     */
    async generateBiasAnalysisData(modelA, modelB, parameter) {
        // Simuler des statistiques d'analyse
        return {
            mean_bias: (Math.random() - 0.5) * 4,
            mean_mae: Math.random() * 3 + 1,
            mean_rmse: Math.random() * 4 + 2,
            mean_correlation: Math.random() * 0.5 + 0.5,
            mean_r_squared: Math.random() * 0.5 + 0.3,
            n_periods: 24,
            bias_std: Math.random() * 2,
            model_a: modelA,
            model_b: modelB,
            parameter: parameter
        };
    }
    
    /**
     * Génère une plage de temps pour l'analyse
     */
    generateTimeRange() {
        const timestamps = [];
        const now = new Date();
        
        for (let i = 23; i >= 0; i--) {
            const time = new Date(now.getTime() - i * 3600000); // Dernières 24 heures
            timestamps.push(time.toISOString().slice(0, 16).replace(':', '-'));
        }
        
        return timestamps;
    }
    
    /**
     * Détruit tous les graphiques
     */
    destroy() {
        if (this.timelineChart) {
            this.timelineChart.destroy();
            this.timelineChart = null;
        }
        
        if (this.comparisonChart) {
            this.comparisonChart.destroy();
            this.comparisonChart = null;
        }
        
        if (this.biasChart) {
            this.biasChart.destroy();
            this.biasChart = null;
        }
    }
}

// Exporter la classe pour utilisation dans d'autres modules
window.WRFChartManager = WRFChartManager;