// Configuración de las Gráficas (Chart.js)
let chartTemperatura;
let chartHumedad;

document.addEventListener('DOMContentLoaded', function() {
    initCharts();
    actualizarDatos();
    // Requisito del PDF: Actualizar cada 3 segundos
    setInterval(actualizarDatos, 3000);
});

function initCharts() {
    const ctxTemp = document.getElementById('graficaTemperatura').getContext('2d');
    const ctxHum = document.getElementById('graficaHumedad').getContext('2d');

    chartTemperatura = new Chart(ctxTemp, {
        type: 'bar',
        data: { labels: [], datasets: [{ label: 'Temperatura (°C)', data: [], backgroundColor: 'rgba(255, 99, 132, 0.5)' }] },
        options: { responsive: true, scales: { y: { beginAtZero: true } } }
    });

    chartHumedad = new Chart(ctxHum, {
        type: 'bar',
        data: { labels: [], datasets: [{ label: 'Humedad (%)', data: [], backgroundColor: 'rgba(54, 162, 235, 0.5)' }] },
        options: { responsive: true, scales: { y: { beginAtZero: true, max: 100 } } }
    });
}

async function actualizarDatos() {
    try {
        // En C# usarías HttpClient, aquí usamos fetch
        const response = await fetch('/api/datos/');
        const data = await response.json();

        // 1. Actualizar Tarjetas HTML
        const container = document.getElementById('tarjetas-container');
        container.innerHTML = ''; // Limpiar anterior

        // Iterar sobre los municipios recibidos (Object.keys es como data.Keys en C#)
        const municipios = Object.keys(data);

        if (municipios.length === 0) {
            document.getElementById('status-connection').innerText = "Estado: Esperando datos MQTT...";
            container.innerHTML = '<div class="col-12 text-center"><p class="text-muted">No han llegado datos todavía...</p></div>';
            return;
        }

        document.getElementById('status-connection').innerText = "Estado: Recibiendo datos 🟢";

        // Arrays para las gráficas
        let labels = [];
        let temps = [];
        let hums = [];

        municipios.forEach(muni => {
            const info = data[muni];
            const temp = info.temperatura;
            const hum = info.humedad;

            // Guardar datos para gráficas
            labels.push(muni.toUpperCase());
            // Convertimos a numero, si es "--" se vuelve 0
            temps.push(temp !== "--" ? parseFloat(temp) : 0);
            hums.push(hum !== "--" ? parseFloat(hum) : 0);

            // Crear tarjeta HTML (Bootstrap Card)
            const html = `
                <div class="col-md-4 mb-3">
                    <div class="card card-dato shadow-sm border-start border-4 border-primary">
                        <div class="card-body">
                            <h5 class="card-title text-uppercase fw-bold">${muni}</h5>
                            <div class="d-flex justify-content-between mt-3">
                                <div>
                                    <small class="text-muted">Temperatura</small>
                                    <h3 class="${temp > 35 ? 'text-danger' : 'text-dark'}">${temp}°C</h3>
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

        // 2. Actualizar Gráficas
        actualizarGrafica(chartTemperatura, labels, temps);
        actualizarGrafica(chartHumedad, labels, hums);

    } catch (error) {
        console.error("Error obteniendo datos:", error);
    }
}

function actualizarGrafica(chart, labels, data) {
    chart.data.labels = labels;
    chart.data.datasets[0].data = data;
    chart.update();
}