# servidor_mcp/handlers/gemma_handler.py
import subprocess
import json

def preguntar_a_gemma(prompt: str) -> str:
    """
    Envía el prompt al modelo Gemma (vía Ollama) y devuelve su respuesta como texto.
    """
    try:
        # Ejecuta el comando de Ollama
        result = subprocess.run(
            ["ollama", "run", "gemma-mcp", prompt],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return f"Error ejecutando Gemma: {e.stderr}"
