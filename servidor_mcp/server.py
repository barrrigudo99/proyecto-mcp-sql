# servidor_mcp/server.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from servidor_mcp.handlers.gemma_handler import preguntar_a_gemma
from servidor_mcp.handlers.mysql_handler import ejecutar_query
import logging
import json
import re

# 🔹 Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("mcp_logger")

app = FastAPI(title="Servidor MCP - Gemma + MySQL 🐥")

# 🔹 Modelo de datos para recibir preguntas desde el cliente
class Pregunta(BaseModel):
    texto: str  # Texto de la pregunta que enviará el cliente

@app.post("/query")
def procesar_pregunta(pregunta: Pregunta):
    """
    Recibe una pregunta del cliente MCP, la interpreta con Gemma,
    ejecuta la consulta SQL en la base correcta y devuelve una respuesta natural.
    """
    try:
        # 1️⃣ Generar prompt para Gemma: pedir SQL + nombre de base de datos
        prompt_sql = f"""
Convierte esta pregunta en una consulta SQL válida para MySQL.
Devuelve solo un JSON con dos campos:
- "database": nombre de la base de datos
- "sql": consulta SQL válida que incluya el nombre de la base antes de la tabla (ejemplo: SELECT * FROM moviles.celulares;)
Pregunta: {pregunta.texto}
"""
        logger.info(f"Prompt enviado a Gemma:\n{prompt_sql.strip()}")

        # 2️⃣ Llamar a Gemma
        respuesta_gemma = preguntar_a_gemma(prompt_sql).strip()
        logger.info(f"Respuesta cruda de Gemma:\n{respuesta_gemma}")


        # 3️⃣ Limpiar posibles bloques Markdown y extraer únicamente JSON
        json_blocks = re.findall(r"```json(.*?)```", respuesta_gemma, flags=re.DOTALL)
        if not json_blocks:
            raise HTTPException(status_code=500, detail="No se encontró bloque JSON en la respuesta de Gemma")
        clean_response = json_blocks[-1].strip()  # tomar el último bloque JSON
        logger.info(f"Respuesta limpia de Gemma:\n{clean_response}")

        # 4️⃣ Parsear la respuesta JSON
        try:
            data = json.loads(clean_response)
            db = data.get("database")
            sql_query = data.get("sql")
            if not db or not sql_query:
                raise ValueError("Faltan 'database' o 'sql' en el JSON devuelto")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error parseando respuesta JSON de Gemma: {e}")

        # 5️⃣ Limpiar posibles bloques Markdown ```sql``` que Gemma pueda devolver
        if sql_query.startswith("```") and sql_query.endswith("```"):
            sql_query = "\n".join(sql_query.split("\n")[1:-1]).strip()

        logger.info(f"SQL final a ejecutar en DB '{db}':\n{sql_query}")

        # 6️⃣ Ejecutar la consulta SQL en la base correcta
        resultados = ejecutar_query(sql_query, database=db)
        logger.info(f"Resultados obtenidos: {resultados}")

        # 7️⃣ Generar respuesta natural con Gemma
        prompt_respuesta = f"""
Pregunta original: {pregunta.texto}
Consulta SQL ejecutada: {sql_query}
Resultados: {resultados}
Responde en lenguaje natural con un resumen claro.
"""
        respuesta_final = preguntar_a_gemma(prompt_respuesta)
        logger.info(f"Respuesta final generada por Gemma:\n{respuesta_final}")

        return {
            "respuesta": respuesta_final,
            "sql": sql_query,
            "resultados": resultados,
            "database": db
        }

    except Exception as e:
        logger.error(f"❌ Error en procesamiento: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
def home():
    return {"mensaje": "Servidor MCP funcionando correctamente 🐥"}
