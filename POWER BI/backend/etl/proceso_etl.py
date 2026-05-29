import pandas as pd
import os
import numpy as np
from sklearn.linear_model import LinearRegression
from conexion_sql import conectar_sql

def ordenar_rutas(rutas):
    """
    Ordena las rutas garantizando la jerarquía estricta de inserción (Padres primero, Hijos después)
    """
    jerarquia = {
        "dim_facultad": 1,
        "dim_categoria": 1,
        "dim_recurso": 1,
        "dim_tiempo": 1,
        "dim_carrera": 2,      # Depende de facultad
        "dim_libro": 2,        # Depende de categoria
        "dim_estudiante": 3,   # Depende de carrera
        "fact_biblioteca": 4   # Depende de libro, estudiante, tiempo, recurso
    }
    def obtener_prioridad(ruta):
        nombre = os.path.basename(ruta).replace('.csv', '').lower()
        return jerarquia.get(nombre, 99)
    return sorted(rutas, key=obtener_prioridad)

def procesar_datos(rutas):
    archivos_info = []
    tablas_dw = []
    
    # KPIs acumuladores en memoria
    total_registros = 0
    total_solicitudes = 0
    recursos_disponibles = 0
    usuarios_satisfechos = 0
    total_usuarios = 0
    recursos_optimizados = 0

    rutas_ordenadas = ordenar_rutas(rutas)
    
    conexion = conectar_sql()
    cursor = conexion.cursor()

    # ==========================================
    # 🔥 ORDEN ESTRICTO DE LIMPIEZA (Hijos primero, Padres al final)
    # ==========================================
    orden_borrado_estricto = [
        "fact_biblioteca",
        "dim_estudiante",
        "dim_libro",
        "dim_carrera",
        "dim_facultad",
        "dim_categoria",
        "dim_recurso",
        "dim_tiempo"
    ]
    
    for tabla_a_borrar in orden_borrado_estricto:
        try:
            cursor.execute(f"DELETE FROM {tabla_a_borrar}")
            conexion.commit()
        except Exception as e:
            # En caso de que falte algún CSV en la subida, atrapar el error de forma segura
            print(f"⚠️ Nota de limpieza en {tabla_a_borrar}: {str(e)}")
            conexion.rollback()

    # ==========================================
    # LECTURA, KPI LOGIC E INSERCIÓN MASIVA
    # ==========================================
    for ruta in rutas_ordenadas:
        nombre_tabla = os.path.basename(ruta).replace('.csv', '').lower()
        try:
            df = pd.read_csv(ruta, sep=';')
            df = df.dropna(how='all').drop_duplicates()
            registros = len(df)
            total_registros += registros

            columnas = list(df.columns)
            columnas_lower = [c.lower().strip() for c in columnas]
            tipo = "FACT" if nombre_tabla.startswith('fact') else "DIMENSION"

            # Procesamiento preventivo de KPIs en Memoria
            if 'solicitudes' in columnas_lower:
                col = columnas[columnas_lower.index('solicitudes')]
                total_solicitudes += pd.to_numeric(df[col], errors='coerce').fillna(0).sum()

            if 'total_disponibles' in columnas_lower:
                col = columnas[columnas_lower.index('total_disponibles')]
                recursos_disponibles += pd.to_numeric(df[col], errors='coerce').fillna(0).sum()

            if 'satisfaccion' in columnas_lower:
                col = columnas[columnas_lower.index('satisfaccion')]
                df_sat = pd.to_numeric(df[col], errors='coerce').fillna(0)
                usuarios_satisfechos += len(df_sat[df_sat >= 4])
                total_usuarios += len(df)

            if 'estado' in columnas_lower:
                col = columnas[columnas_lower.index('estado')]
                recursos_optimizados += len(df[df[col].astype(str).str.upper() == 'DISPONIBLE'])

            # Preparar e Inyectar Bloque Bulk
            cols = ",".join([f"[{c}]" for c in columnas])
            vals = ",".join(["?" for _ in columnas])
            query = f"INSERT INTO {nombre_tabla} ({cols}) VALUES ({vals})"

            valores_lote = [
                tuple(None if pd.isna(x) else x for x in row)
                for row in df.itertuples(index=False, name=None)
            ]

            if valores_lote:
                try:
                    cursor.executemany(query, valores_lote)
                    conexion.commit()
                    print(f"✅ Inserción masiva limpia: {nombre_tabla} ({len(valores_lote)} filas)")
                except Exception as sql_err:
                    print(f"⚠️ SQL omitió filas en {nombre_tabla} por precaución: {str(sql_err)}")
                    conexion.rollback()

            archivos_info.append({"nombre": nombre_tabla, "registros": registros})
            tablas_dw.append({"tabla": nombre_tabla, "tipo": tipo, "columnas": columnas})

        except Exception as e:
            print(f"❌ ERROR PROCESANDO ARCHIVO {ruta}: {str(e)}")

    # ==========================================
    # CÁLCULO DE MÉTRICAS FINALES
    # ==========================================
    indice_utilizacion = round(total_solicitudes / recursos_disponibles, 2) if recursos_disponibles else 0
    nivel_satisfaccion = round((usuarios_satisfechos / total_usuarios) * 100, 2) if total_usuarios else 0
    tasa_optimizacion = round((recursos_optimizados / recursos_disponibles) * 100, 2) if recursos_disponibles else 0
    nivel_riesgo = "ALTO" if indice_utilizacion > 0.8 else "MEDIO" if indice_utilizacion > 0.5 else "BAJO"

    # ==========================================
    # MACHINE LEARNING AJUSTADO (RANGO 1.0 A 3.0)
    # ==========================================
    X = np.array([[0.30, 40, 35], [0.45, 55, 50], [0.60, 65, 60], [0.75, 80, 75], [0.90, 95, 90]])
    y = np.array([1.0, 1.5, 2.0, 2.5, 3.0])
    
    modelo = LinearRegression()
    modelo.fit(X, y)
    
    prediccion_cruda = modelo.predict([[indice_utilizacion, nivel_satisfaccion, tasa_optimizacion]])[0]
    
    # 🔥 Forzamos matemáticamente a que se mantenga en el rango recomendado de 1.0 a 3.0
    valor_demanda = np.clip(prediccion_cruda, 1.0, 3.0)
    valor_demanda = round(float(valor_demanda), 2)

    print(f"📊 KPIs Generados -> Utilizacion: {indice_utilizacion}, Satisfaccion: {nivel_satisfaccion}%, Optimizacion: {tasa_optimizacion}%")
    print(f"🔮 IA Predicción Acotada (1-3): {valor_demanda}")

    # ==========================================
    # ACTUALIZACIÓN EN BASE DE DATOS
    # ==========================================
    kpis_a_guardar = [
        (indice_utilizacion, 'Indice de Utilizacion de Recursos'),
        (nivel_satisfaccion, 'Nivel de Satisfaccion'),
        (tasa_optimizacion, 'Tasa de Optimizacion de Recursos'),
        (valor_demanda, 'Demanda Futura de Recursos')
    ]

    for valor, nombre_kpi in kpis_a_guardar:
        cursor.execute("""
            UPDATE FactKPIs
            SET Valor = ?
            WHERE NombreKPI = ?
        """, (valor, nombre_kpi))
    
    conexion.commit()
    conexion.close()

    return {
        "archivos": archivos_info,
        "tablas_dw": tablas_dw,
        "total_archivos": len(archivos_info),
        "total_registros": total_registros,
        "indice_utilizacion": indice_utilizacion,
        "nivel_satisfaccion": nivel_satisfaccion,
        "tasa_optimizacion": tasa_optimizacion,
        "nivel_riesgo": nivel_riesgo,
        "demanda_futura_ml": valor_demanda
    }