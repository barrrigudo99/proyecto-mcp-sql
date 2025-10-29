# servidor_mcp/config.py
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "barri",          # 🔹 Cambia por tu usuario MySQL
    "password": "1234", # 🔹 Cambia por tu contraseña
    "database": "moviles" # 🔹 Cambia por tu base de datos
}


# 🔹 Lista de bases de datos disponibles
DATABASES = [
    "moviles",
    "coches",
]