let datosGlobal = {}; // ✅ TODO el backend vive aquí
let pasoActual = 1;

// =========================
// MOSTRAR PASOS
// =========================
function mostrarPaso(numero){

    if(numero > pasoActual){
        return;
    }

    document.querySelectorAll('.paso').forEach(paso => {
        paso.classList.add('oculto');
    });

    document
    .getElementById('paso' + numero)
    .classList.remove('oculto');
}

// =========================
// DESBLOQUEAR PASO
// =========================
function desbloquearPaso(numero){

    document.getElementById('btn' + numero).disabled = false;
    pasoActual = numero;
}

// =========================
// CONTINUAR PASO
// =========================
function continuarPaso(actual){

    let siguiente = actual + 1;

    desbloquearPaso(siguiente);
    mostrarPaso(siguiente);

    if(siguiente === 3) generarETL();
    if(siguiente === 4) generarDW();
    if(siguiente === 5) generarPrediccion();
    if(siguiente === 6) generarKPIs();
    if(siguiente === 7) generarDashboard();
}

// =========================
// PROCESAR DATOS (UPLOAD)
// =========================
async function procesarDatos(event){

    if(event) event.preventDefault();

    let archivos = document.getElementById('archivos').files;

    if(archivos.length === 0){
        alert("Debes cargar archivos CSV");
        return;
    }

    let formData = new FormData();

    for(let archivo of archivos){
        formData.append('archivos', archivo);
    }

    try{

        let respuesta = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        let datos = await respuesta.json();

        console.log(datos);

        if(!datos.success){
            alert("Error backend: " + datos.error);
            return;
        }

        // ✅ FIX GLOBAL
        datosGlobal = datos;

        document.getElementById('estadoCarga').innerHTML =
            "✔ Archivos procesados correctamente";

        desbloquearPaso(2);
        generarValidacion();
        mostrarPaso(2);

    }catch(error){
        console.log(error);
        alert("Error conectando con Flask");
    }
}

// =========================
// VALIDACIÓN
// =========================
function generarValidacion(){

    let contenido = "";

    datosGlobal.archivos.forEach(archivo => {

        contenido += `
            <div class="archivo-card">
                <h4>${archivo.nombre}</h4>
                <p>Registros: ${archivo.registros}</p>
            </div>
        `;
    });

    contenido += `
        <button class="continuar-btn" onclick="continuarPaso(2)">
            Continuar al ETL
        </button>
    `;

    document.getElementById('validacionContenido').innerHTML = contenido;
}

// =========================
// ETL
// =========================
function generarETL(){

    document.getElementById('etlResultado').innerHTML = `
        <div class="card etl">
            <h3>EXTRACCIÓN</h3>
            <p>✔ Archivos CSV cargados</p>
        </div>

        <div class="card etl">
            <h3>TRANSFORMACIÓN</h3>
            <p>✔ Limpieza de datos</p>
            <p>✔ Normalización</p>
        </div>

        <div class="card etl">
            <h3>CARGA</h3>
            <p>✔ Modelo dimensional generado</p>
        </div>

        <button class="continuar-btn" onclick="continuarPaso(3)">
            Continuar al DW
        </button>
    `;
}

// ==========================================
// DATA WAREHOUSE DIAGRAM FIX
// ==========================================
async function generarDW(){
    let res = await fetch('/dw');
    let data = await res.json();

    if(!data.success){
        alert("Error cargando DW: " + data.error);
        return;
    }

    datosGlobal.tablas_dw = data.tablas;
    datosGlobal.relaciones = data.relaciones || [];

    let html = `
    <div class="dw-diagrama" id="dwDiagrama">
        <svg id="lineasDW"></svg>
    `;

data.tablas.forEach((tabla, index) => {

    const columnas = 3;

    const fila = Math.floor(index / columnas);
    const columna = index % columnas;

    const top = 80 + (fila * 280);
    const left = 50 + (columna * 320);

    html += `
    <div class="dw-tabla" 
        id="tabla-${tabla.tabla.toLowerCase()}" 
        style="
            position:absolute;
            top:${top}px;
            left:${left}px;
        ">

        <h3>${tabla.tabla}</h3>

        <p class="tipo">${tabla.tipo}</p>

        ${tabla.columnas.map(col => `
            <div class="campo">${col}</div>
        `).join('')}

    </div>
    `;
});

html += `
    <button class="continuar-btn dw-btn" onclick="continuarPaso(4)">
        Continuar a IA
    </button>
</div>`;

document.getElementById('dwContenido').innerHTML = html;

activarMovimientoTablas();

setTimeout(() => {
    dibujarRelaciones();
}, 300);
}

function dibujarRelaciones(){
    if(!datosGlobal.relaciones || !datosGlobal.tablas_dw) return;

    const svg = document.getElementById('lineasDW');
    const contenedor = document.getElementById('dwDiagrama');
    if(!svg || !contenedor) return;

    svg.innerHTML = "";
    svg.setAttribute("width", contenedor.scrollWidth);
    svg.setAttribute("height", contenedor.scrollHeight);

    datosGlobal.relaciones.forEach(rel => {
        let origen = document.getElementById(`tabla-${rel.origen.toLowerCase()}`);
        let destino = document.getElementById(`tabla-${rel.destino.toLowerCase()}`);

        if(!origen || !destino) return;

        let linea = document.createElementNS("http://www.w3.org/2000/svg", "line");
        linea.setAttribute("x1", origen.offsetLeft + origen.offsetWidth / 2);
        linea.setAttribute("y1", origen.offsetTop + origen.offsetHeight / 2);
        linea.setAttribute("x2", destino.offsetLeft + destino.offsetWidth / 2);
        linea.setAttribute("y2", destino.offsetTop + destino.offsetHeight / 2);
        linea.setAttribute("stroke", "#0ea5e9");
        linea.setAttribute("stroke-width", "3");

        svg.appendChild(linea);
    });
}

// =========================
// MOVER TABLAS
// =========================
function activarMovimientoTablas(){

    document.querySelectorAll('.dw-tabla').forEach(tabla => {

        let offsetX = 0;
        let offsetY = 0;
        let moviendo = false;

        tabla.addEventListener('mousedown', (e) => {

            moviendo = true;

            offsetX = e.clientX - tabla.offsetLeft;
            offsetY = e.clientY - tabla.offsetTop;

            tabla.style.cursor = 'grabbing';
        });

        document.addEventListener('mousemove', (e) => {

            if(!moviendo) return;

            tabla.style.left = (e.clientX - offsetX) + 'px';
            tabla.style.top = (e.clientY - offsetY) + 'px';

            dibujarRelaciones();
        });

        document.addEventListener('mouseup', () => {
            moviendo = false;
            tabla.style.cursor = 'grab';
        });
    });
}

// ==========================================
// IA PREDICTIVA (ACTUALIZADO PARA 4 MODELOS)
// ==========================================
function generarPrediccion() {
    const predicciones = datosGlobal.predicciones; 

    if (!predicciones || predicciones.length === 0) {
        document.getElementById('prediccionContenido').innerHTML = `
            <h3>Analítica Predictiva</h3>
            <p>🔴 No hay datos de Machine Learning disponibles.</p>
        `;
        return;
    }

    let html = `
        <h3>Analítica Predictiva con Machine Learning</h3>
        <div class="predicciones-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px; margin-bottom: 20px;">
    `;

    predicciones.forEach(pred => {
        const variable = pred[0];
        // Únicamente la tarjeta del Índice de Entregas Saludables debe llevar el símbolo % en su valor macro
        const esPorcentaje = variable.includes("Índice");
        const valor = parseFloat(pred[1]).toFixed(2) + (esPorcentaje ? "%" : "");
        const tipoMetrica = pred[2];
        const exactitud = pred[3];
        const precision = pred[4];

        html += `
            <div class="card ia-card" style="border: 1px solid #0ea5e9; padding: 20px; border-radius: 8px; background-color: #0f172a; color: white; min-height: 200px;">
                <h4 style="color: #38bdf8; margin-top: 0; font-size: 16px; min-height: 40px;">${variable}</h4>
                <p style="font-size: 28px; font-weight: bold; margin: 10px 0; color: #ffffff;">${valor}</p>
                <hr style="border-color: #1e293b; margin: 15px 0;">
                <div style="font-size: 12px; color: #94a3b8; line-height: 1.8;">
                    <p style="margin: 4px 0;"><strong>Métrica base:</strong> ${tipoMetrica}</p>
                    <p style="margin: 4px 0;"><span style="color: #4ade80;">●</span> <strong>Exactitud / MAE:</strong> ${exactitud}</p>
                    <p style="margin: 4px 0;"><span style="color: #60a5fa;">●</span> <strong>Precisión Score:</strong> ${precision}</p>
                </div>
            </div>
        `;
    });

    html += `
        </div>
        <div style="margin-top: 20px;">
            <button class="continuar-btn" onclick="continuarPaso(5)">
                Continuar a KPIs
            </button>
        </div>
    `;

    document.getElementById('prediccionContenido').innerHTML = html;
}

// =========================
// KPIs
// =========================
function generarKPIs(){

    const kpis = datosGlobal.kpis;

    const util = parseFloat(
        kpis["Indice de Utilizacion de Recursos"]
    );

    const sat = parseFloat(
        kpis["Nivel de Satisfaccion"]
    );

    const opt = parseFloat(
        kpis["Tasa de Optimizacion de Recursos"]
    );

    const dem = parseFloat(
        kpis["Demanda Futura de Recursos"]
    );

    document.getElementById('kpiContenido').innerHTML = `
    
        <div class="kpi">
            <h3>Utilización</h3>
            <p>${util}</p>
            <small>${clasificarUtilizacion(util)}</small>
        </div>

        <div class="kpi">
            <h3>Satisfacción</h3>
            <p>${sat}%</p>
            <small>${clasificarSatisfaccion(sat)}</small>
        </div>

        <div class="kpi">
            <h3>Optimización</h3>
            <p>${opt}%</p>
            <small>${clasificarOptimizacion(opt)}</small>
        </div>

        <div class="kpi">
            <h3>Demanda futura</h3>
            <p>${dem}</p>
            <small>${clasificarDemanda(dem)}</small>
        </div>

        <button class="continuar-btn"
        onclick="continuarPaso(6)">
            Continuar al Dashboard
        </button>

    `;
}
// =========================
// DASHBOARD FINAL
// =========================
function generarDashboard(){

    document.getElementById('dashboardContenido').innerHTML = `

        <div class="dashboard-final">

            <h3>Dashboard Inteligente</h3>

            <p>
                El procesamiento ETL,
                el modelo dimensional,
                los KPIs y la analítica predictiva
                fueron generados correctamente.
            </p>

            <button class="continuar-btn"
            style="background-color:#eab308;
                   color:black;
                   font-weight:bold;"
            onclick="ejecutarLanzamientoBI()">

                🚀 Abrir Dashboard Actualizado

            </button>

        </div>
    `;
}

function clasificarUtilizacion(valor){

    if(valor > 1){
        return "🟢 Alta";
    }
    else if(valor >= 0.5){
        return "🟠 Óptima";
    }
    else{
        return "🔴 Baja";
    }
}

function clasificarSatisfaccion(valor){

    if(valor >= 85){
        return "🟢 Alta";
    }
    else if(valor >= 60){
        return "🟠 Media";
    }
    else{
        return "🔴 Baja";
    }
}

function clasificarOptimizacion(valor){

    if(valor > 85){
        return "🟢 Óptima";
    }
    else if(valor >= 60){
        return "🟠 Regular";
    }
    else{
        return "🔴 Baja";
    }
}

// =========================
// EJECUTAR LANZAMIENTO
// =========================
async function ejecutarLanzamientoBI() {
    try {

        let res = await fetch('/abrir-dashboard');
        let data = await res.json();

        if(!data.success){
            alert("Error al abrir Power BI: " + data.error);
            return;
        }

        console.log(data.mensaje);

    } catch(error) {

        console.error(error);
        alert("Error conectando con el servidor Flask");
    }
}

function clasificarDemanda(valor){

    if(valor >= 2.5){
        return "🟢 ALTA";
    } 
    else if(valor >= 1.5){
        return "🟠 MEDIA";
    } 
    else {
        return "🔴 BAJA";
    }
}

window.addEventListener('resize', () => {
    setTimeout(() => {
        dibujarRelaciones();
    }, 300);
});