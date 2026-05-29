import pyodbc

def conectar_sql():

    conexion = pyodbc.connect(

        'DRIVER={SQL Server};'
        'SERVER=localhost\\SQLEXPRESS;'
        'DATABASE=DW_BIBLIOTECA;'
        'Trusted_Connection=yes;'
    )

    return conexion