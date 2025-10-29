# servidor_mcp/handlers/mysql_handler.py
import pymysql
from servidor_mcp.config import MYSQL_CONFIG

def ejecutar_query(sql: str, database: str = None):
    """
    Ejecuta la consulta SQL en la base de datos especificada y devuelve los resultados.
    Si el SQL ya contiene el nombre de la base (ej: coches.autos), no es necesario pasar `database`.
    """
    db_name = database if database else MYSQL_CONFIG["database"]
    connection = None
    cursor = None

    try:
        # Conectar a MySQL
        connection = pymysql.connect(
            host=MYSQL_CONFIG["host"],
            user=MYSQL_CONFIG["user"],
            password=MYSQL_CONFIG["password"],
            # Si el SQL ya tiene base.tabla, se puede omitir `database=db_name`
            cursorclass=pymysql.cursors.DictCursor
        )
        cursor = connection.cursor()

        cursor.execute(sql)
        resultados = cursor.fetchall()
        return resultados

    except pymysql.MySQLError as e:
        raise Exception(f"Error ejecutando query: {e}")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
