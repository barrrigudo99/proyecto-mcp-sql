# servidor_mcp/handlers/mysql_handler.py
import mysql.connector
from servidor_mcp.config import MYSQL_CONFIG

def ejecutar_query(query: str):
    """
    Ejecuta una consulta SQL en MySQL y devuelve los resultados.
    """
    connection = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = connection.cursor(dictionary=True)
    cursor.execute(query)
    results = cursor.fetchall()
    connection.close()
    return results
