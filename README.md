# Pipeline ETL de Reseñas de Videojuegos con IA Estructurada (LLMOps)

MVP funcional en Python que extrae comentarios de jugadores desde un archivo CSV, los limpia con **Pandas**, los procesa en lotes mediante la **API de Gemini** garantizando salidas estructuradas en **JSON (Pydantic)** con reintentos automáticos (*backoff exponencial*), y carga los resultados validados en **SQLite** y **Excel**.

## Características principales
- **Extracción y limpieza:** Lectura de datos crudos y deduplicación con `pandas`.
- **Contrato de datos (JSON Schema):** Validación estricta de sentimientos, categorías y detección de tickets de soporte mediante `pydantic`.
- **Resiliencia:** Manejo de errores de API y reintentos con espera exponencial.
- **Seguridad:** Gestión de credenciales mediante variables de entorno (`.env` excluido en `.gitignore`).
- **Almacenamiento:** Exportación automática a base de datos relacional (`SQLite`) y reporte tabular (`Excel`).

## Estructura del proyecto
```
game-reviews-llm-etl/
├── pipeline_llm.py       # Script principal del flujo ETL y llamadas a la API
├── resenas_juegos.csv    # Dataset de entrada con reseñas de muestra
├── requirements.txt      # Dependencias del proyecto
├── .env.example          # Plantilla de variables de entorno requeridas
└── .gitignore            # Exclusión de secretos (.env), entorno (.venv/) y salidas locales
```

## Instalación y ejecución local

1. **Crear el entorno virtual en la carpeta del proyecto:**
- ***bash***

python -m venv .venv

2. **Activar el entorno virtual e instalar dependencias:**
	• En Windows (PowerShell/Git Bash):
- ***bash***

.venv\Scripts\activate
pip install -r requirements.txt

3. **Configurar variables de entorno:**
Crea un archivo .env en la raíz a partir de .env.example y agrega tu clave de API:
- ***env***

GEMINI_API_KEY=tu_api_key_aqui

4. **Ejecutar el pipeline:**
- ***bash***

python pipeline_llm.py

Al finalizar, se generarán automáticamente los archivos salida_procesada.xlsx y videojuegos_analytics.db.