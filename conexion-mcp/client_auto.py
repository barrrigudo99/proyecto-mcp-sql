import requests
import json
import subprocess
import re

# Función para enviar la pregunta a Gemma
def pregunta_a_gemma(pregunta):
    resultado = subprocess.run(
        ["ollama", "run", "gemma-mcp", "--prompt", pregunta],
        capture_output=True,
        text=True
    )
    return resultado.stdout.strip()

# Función para enviar la consulta SQL al servidor MCP
def consulta_mcp(sql_query):
    url = "http://127.0.0.1:4000/mcp/query"
    payload = {"query": sql_query}
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, json=payload, headers=headers)
    return response.json()

# Función para extraer SQL de la respuesta de Gemma
def extraer_sql(texto):
    # Busca bloques de código SQL ```sql ... ```
    match = re.search(r"```sql(.*?)```", texto, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    # Si no hay bloque, intenta detectar un SELECT simple
    match_simple = re.search(r"(SELECT .*?;?)", texto, re.IGNORECASE)
    if match_simple:
        return match_simple.group(1).strip()
    return None

# Función principal
def main():
    while True:
        pregunta = input("Pregunta a Gemma (o 'salir' para terminar): ")
        if pregunta.lower() == "salir":
            break
        
        # 1️⃣ Gemma genera la SQL
        gemma_respuesta = pregunta_a_gemma(pregunta)
        print("\n[Gemma generó]:\n", gemma_respuesta)
        
        # 2️⃣ Extraer SQL automáticamente
        sql_query = extraer_sql(gemma_respuesta)
        if sql_query:
            # 3️⃣ Ejecutar la consulta en MCP
            resultado = consulta_mcp(sql_query)
            print("\n[Resultado MySQL]:\n", json.dumps(resultado, indent=2))
        else:
            print("\nNo se detectó una consulta SQL en la respuesta de Gemma.")

if __name__ == "__main__":
    main()
