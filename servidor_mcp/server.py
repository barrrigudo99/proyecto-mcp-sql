# servidor_mcp/server.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from servidor_mcp.handlers.gemma_handler import preguntar_a_gemma
from servidor_mcp.handlers.mysql_handler import ejecutar_query
import logging
from colorlog import ColoredFormatter   


# 🔹 Configuración de colorlog
formatter = ColoredFormatter(
    "%(log_color)s%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S",
    log_colors={
        "DEBUG": "cyan",
        "INFO": "green",
        "WARNING": "yellow",
        "ERROR": "red",
        "CRITICAL": "red,bg_white",
    }
)
handler = logging.StreamHandler()
handler.setFormatter(formatter)

logger = logging.getLogger("mcp_logger")
logger.addHandler(handler)
logger.setLevel(logging.DEBUG)  # Muestra todos los niveles DEBUG+


app = FastAPI(title="Servidor MCP - Gemma + MySQL 🐥")

# 🔹 Modelo de datos para recibir preguntas desde el cliente
class Pregunta(BaseModel):
    texto: str

@app.post("/query")
def procesar_pregunta(pregunta: Pregunta):
    """
    Recibe una pregunta del cliente MCP, la interpreta con Gemma,
    ejecuta la consulta SQL y devuelve una respuesta natural.
    """
    try:
        # 1️⃣ Generar prompt para Gemma: pedir solo SQL puro
        prompt_sql = (
            f"Convierte esta pregunta en una consulta SQL válida para MySQL. "
            f"Devuelve solo el SQL puro, sin explicaciones ni bloques de código.\n"
            f"Pregunta: {pregunta.texto}"
        )
        sql_query = preguntar_a_gemma(prompt_sql).strip()
        logger.info(f"SQL generado por Gemma: {sql_query}")

        # 2️⃣ Limpiar posibles bloques Markdown ```sql ``` que Gemma pueda devolver
        if sql_query.startswith("```") and sql_query.endswith("```"):
            sql_query = "\n".join(sql_query.split("\n")[1:-1]).strip()

        # 3️⃣ Ejecutar la consulta SQL
        resultados = ejecutar_query(sql_query)
        logger.info(f"SQL generado por Gemma (limpiado): {sql_query}")


        # 4️⃣ Pedir a Gemma que explique los resultados
        prompt_respuesta = (
            f"Pregunta original: {pregunta.texto}\n"
            f"Consulta SQL ejecutada: {sql_query}\n"
            f"Resultados: {resultados}\n"
            f"Responde en lenguaje natural con un resumen claro."
        )
        respuesta_final = preguntar_a_gemma(prompt_respuesta)

        print(f"respuesta_final: "+respuesta_final)

        return {"respuesta": respuesta_final, "sql": sql_query, "resultados": resultados}

    except Exception as e:
        print("❌ Error:", logger.error(f"Error procesando la pregunta: {e}"))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
def home():
    return {"mensaje": "Servidor MCP funcionando correctamente 🐥"}
