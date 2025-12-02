/**
 * Lógica del Frontend para el Dashboard IoT
 * Encargado de:
 * 1. Inicializar gráficas con Chart.js
 * 2. Consultar la API periodicamente
 * 3. Actualizar la interfaz (DOM) dinámicamente
 */

// Variables globales para las instancias de las gráficas
let chartTemperatura;
let chartHumedad;

// Inicialización cuando el documento carga
document.addEventListener('DOMContentLoaded', function() {
    initCharts();
    actualizarDatos();

    // Establecemos el intervalo de actualización automática (3 segundos)
    // según los requerimientos del proyecto.
    setInterval(actualizarDatos, 3000);
});

function initCharts() {
    /**
     * Configura los canvas de Chart.js con opciones básicas.
     * Define colores y escalas iniciales.
     */
    const ctxTemp = document.getElementById('graficaTemperatura').getContext('2d');
    const ctxHum = document.getElementById('graficaHumedad').getContext('2d');

    chartTemperatura = new Chart(ctxTemp, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'Temperatura (°C)',
                data: [],
                backgroundColor: 'rgba(255, 99, 132, 0.5)',
                borderColor: 'rgba(255, 99, 132, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: { y: { beginAtZero: true } }
        }
    });

    chartHumedad = new Chart(ctxHum, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'Humedad (%)',
                data: [],
                backgroundColor: 'rgba(54, 162, 235, 0.5)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: { y: { beginAtZero: true, max: 100 } }
        }
    });
}

async function actualizarDatos() {
    /**
     * Función asíncrona principal.
     * Consulta al servidor y orquesta la actualización visual.
     */
    try {
        // Petición asíncrona a nuestra API Django
        const response = await fetch('/api/datos/');
        const paquete = await response.json();

        // Desestructuración de la respuesta
        const data = paquete.datos;
        const alertas = paquete.alertas;

        // --- MÓDULO 1: GESTIÓN DE ALERTAS ---
        const alertasWrapper = document.getElementById('alertas-wrapper');
        const listaAlertas = document.getElementById('lista-alertas');

        // Lógica de visualización del panel de alertas
        if (alertas && alertas.length > 0) {
            alertasWrapper.style.display = 'block';
            listaAlertas.innerHTML = ''; // Limpiar lista previa

            // Renderizado de cada alerta
            alertas.forEach(alerta => {
                listaAlertas.innerHTML += `
                    <li>
                        <strong>${alerta.hora} - ${alerta.municipio.toUpperCase()}:</strong>
                        ${alerta.mensaje}
                    </li>`;
            });
        } else {
            alertasWrapper.style.display = 'none';
        }

        // --- MÓDULO 2: TARJETAS DE SENSORES ---
        const container = document.getElementById('tarjetas-container');
        container.innerHTML = ''; // Limpiar contenedor

        const municipios = Object.keys(data);

        // Manejo de estado "Sin conexión / Sin datos"
        if (municipios.length === 0) {
            document.getElementById('status-connection').innerText = "Estado: Esperando datos MQTT...";
            container.innerHTML = '<div class="col-12 text-center"><p class="text-muted">No han llegado datos todavía...</p></div>';
            return;
        }

        document.getElementById('status-connection').innerText = "Estado: Recibiendo datos 🟢";

        // Arrays temporales para actualizar las gráficas posteriormente
        let labels = [];
        let temps = [];
        let hums = [];

        // Generación dinámica de tarjetas HTML por municipio
        municipios.forEach(muni => {
            const info = data[muni];
            const temp = info.temperatura;
            const hum = info.humedad;

            // Preparar datos para Chart.js
            labels.push(muni.toUpperCase());
            temps.push(temp !== "--" ? parseFloat(temp) : 0);
            hums.push(hum !== "--" ? parseFloat(hum) : 0);

            // Determinar clases CSS según umbrales (Ej: Temperatura > 35 es peligro)
            const claseTemp = temp > 35 ? 'text-danger fw-bold' : 'text-dark';

            const html = `
                <div class="col-md-4 mb-3">
                    <div class="card card-dato shadow-sm border-start border-4 border-primary">
                        <div class="card-body">
                            <h5 class="card-title text-uppercase fw-bold">${muni}</h5>
                            <div class="d-flex justify-content-between mt-3">
                                <div>
                                    <small class="text-muted">Temperatura</small>
                                    <h3 class="${claseTemp}">${temp}°C</h3>
                                </div>
                                <div>
                                    <small class="text-muted">Humedad</small>
                                    <h3>${hum}%</h3>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            container.innerHTML += html;
        });

        // --- MÓDULO 3: ACTUALIZACIÓN DE GRÁFICAS ---
        actualizarGrafica(chartTemperatura, labels, temps);
        actualizarGrafica(chartHumedad, labels, hums);

    } catch (error) {
        console.error("Error obteniendo datos de la API:", error);
    }
}

function actualizarGrafica(chart, labels, data) {
    /**
     * Actualiza los datos de una instancia Chart.js y redibuja.
     */
    chart.data.labels = labels;
    chart.data.datasets[0].data = data;
    chart.update();
}