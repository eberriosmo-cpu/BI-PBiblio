# backend/app.py
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from etl.proceso_etl import procesar_datos
from conexion_sql import conectar_sql
from ML.prediccion import calcular_y_guardar_predicciones  # <-- ¡NUEVA IMPORTACIÓN!
import os
import subprocess
import time

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def inicio():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def archivos_frontend(path):
    return send_from_directory(app.static_folder, path)

def obtener_kpis():
    conexion = conectar_sql()
    cursor = conexion.cursor()
    cursor.execute("SELECT NombreKPI, Valor FROM FactKPIs")
    
    raw = {}
    for nombre, valor in cursor.fetchall():
        raw[nombre] = float(valor) if valor is not None else 0
    conexion.close()

    return {
        "Indice de Utilizacion de Recursos": raw.get("Indice de Utilizacion de Recursos", 0),
        "Nivel de Satisfaccion": raw.get("Nivel de Satisfaccion", 0),
        "Tasa de Optimizacion de Recursos": raw.get("Tasa de Optimizacion de Recursos", 0),
        "Demanda Futura de Recursos": raw.get("Demanda Futura de Recursos", 0)
    }

@app.route('/upload', methods=['POST'])
def upload_files():
    try:
        archivos = request.files.getlist('archivos')
        if not archivos or len(archivos) == 0:
            return jsonify({"success": False, "error": "No se recibieron archivos CSV."})

        # Reiniciar valores descriptivos de KPIs antes del nuevo procesamiento
        conexion = conectar_sql()
        cursor = conexion.cursor()
        cursor.execute("UPDATE FactKPIs SET Valor = 0")
        conexion.commit()
        conexion.close()

        rutas = []
        for a in archivos:
            ruta = os.path.join(UPLOAD_FOLDER, a.filename)
            a.save(ruta)
            rutas.append(ruta)

        # 1. Tu proceso ETL original poblará la tabla 'fact_biblioteca'
        resultado = procesar_datos(rutas)

        # 2. Gatillo automático para re-entrenar la IA (Llamando al módulo ML externo)
        ia_status = calcular_y_guardar_predicciones()
        if not ia_status["success"]:
            return jsonify({"success": False, "error": f"Fallo en la IA: {ia_status['error']}"})

        # Consultar KPIs frescos finales para el Dashboard Web tradicional
        kpis_frescos = obtener_kpis()

        return jsonify({
            "success": True,
            "archivos": resultado['archivos'],
            "total_archivos": resultado['total_archivos'],
            "total_registros": resultado['total_registros'],
            "kpis": kpis_frescos,
            "predicciones": ia_status["datos"]
        })

    except Exception as e:
        print("🔥 ERROR EN ENDPOINT /UPLOAD:", str(e))
        return jsonify({"success": False, "error": str(e)})


@app.route('/dw')
def obtener_dw():
    try:
        conexion = conectar_sql()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE='BASE TABLE' AND TABLE_NAME != 'sysdiagrams' AND TABLE_NAME != 'FactPredicciones'
        """)
        tablas = []

        for (nombre,) in cursor.fetchall():
            cursor.execute(f"SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='{nombre}'")
            columnas = [c[0] for c in cursor.fetchall()]
            tipo = "FACT" if nombre.lower().startswith('fact') else "DIMENSION"
            tablas.append({"tabla": nombre, "tipo": tipo, "columnas": columnas})

        cursor.execute("""
            SELECT tp.name AS TablaOrigen, tr.name AS TablaDestino
            FROM sys.foreign_keys fk
            INNER JOIN sys.foreign_key_columns fkc ON fk.object_id = fkc.constraint_object_id
            INNER JOIN sys.tables tp ON fkc.parent_object_id = tp.object_id
            INNER JOIN sys.tables tr ON fkc.referenced_object_id = tr.object_id
        """)
        relaciones = []
        for fila in cursor.fetchall():
            relaciones.append({
                "origen": fila.TablaOrigen.lower(),
                "destino": fila.TablaDestino.lower()
            })

        conexion.close()
        return jsonify({"success": True, "tablas": tablas, "relaciones": relaciones})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/abrir-dashboard', methods=['GET'])
def abrir_dashboard():
    try:
        ruta_dashboard = r"C:\Users\LENOVO\Downloads\5to.pbix"
        if not os.path.exists(ruta_dashboard):
            return jsonify({"success": False, "error": "No se encontró el archivo .pbix"})
        
        os.startfile(ruta_dashboard)
        time.sleep(12) 
        
        script_presentacion = """
        $wshell = New-Object -ComObject Wscript.Shell;
        if ($wshell.AppActivate('Power BI Desktop')) {
            Start-Sleep -m 500;
            
            $wshell.SendKeys('%h'); 
            Start-Sleep -m 300;
            $wshell.SendKeys('r');  
            Start-Sleep -m 5000; 
            
            $wshell.SendKeys('^{F1}');
            Start-Sleep -m 500;

            $wshell.SendKeys('{F11}'); 
        }
        """
        subprocess.run(["powershell", "-Command", script_presentacion], capture_output=True)
        return jsonify({"success": True, "mensaje": "¡Dashboard abierto en modo limpio y actualizado!"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})
    
if __name__ == '__main__':
    app.run(debug=True)