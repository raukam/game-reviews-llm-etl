import os
import time
import sqlite3
import pandas as pd
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Literal
from google import genai

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("Falta GEMINI_API_KEY en el archivo .env")

client = genai.Client(api_key=API_KEY)

class AnalisisResena(BaseModel):
    sentimiento: Literal["Positivo", "Neutro", "Negativo"] = Field(
        description="Sentimiento general del jugador"
    )
    categoria_principal: Literal["Jugabilidad", "Servidores/Red", "Contenido/Modos", "Bugs/Errores"] = Field(
        description="Tema principal al que refiere el comentario"
    )
    requiere_soporte_tecnico: bool = Field(
        description="True si reporta caídas, lag, bugs o errores técnicos; False en caso contrario"
    )
    resumen_ejecutivo: str = Field(
        description="Resumen de máximo 12 palabras del problema o elogio"
    )

def analizar_con_ia(texto_comentario: str, max_reintentos: int = 3) -> dict:
    prompt = f"""
    Analiza la siguiente reseña de un jugador de videojuegos y extrae la información estructurada.
    Reseña: "{texto_comentario}"
    """
    for intento in range(1, max_reintentos + 1):
        try:
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_json_schema": AnalisisResena.model_json_schema(),
                    "temperature": 0.1,
                },
            )
            resultado_validado = AnalisisResena.model_validate_json(response.text)
            return resultado_validado.model_dump()

        except Exception as e:
            print(f"[Intento {intento}/{max_reintentos}] Error en API: {e}")
            if intento == max_reintentos:
                return {
                    "sentimiento": "Error",
                    "categoria_principal": "Bugs/Errores",
                    "requiere_soporte_tecnico": False,
                    "resumen_ejecutivo": "Fallo en procesamiento tras reintentos",
                }
            time.sleep(2 ** intento)

def ejecutar_pipeline():
    print("1. Iniciando extracción desde CSV...")
    df = pd.read_csv("resenas_juegos.csv")
    df = df.dropna(subset=["comentario"]).drop_duplicates(subset=["id_review"]).copy()

    print(f"2. Procesando {len(df)} registros mediante API de Gemini...")
    resultados_ia = []
    for _, fila in df.iterrows():
        analisis = analizar_con_ia(fila["comentario"])
        resultados_ia.append(analisis)

    df_ia = pd.DataFrame(resultados_ia)
    df_final = pd.concat([df.reset_index(drop=True), df_ia], axis=1)

    errores = df_final[df_final["sentimiento"] == "Error"]
    print(f"3. Control de calidad: {len(df_final) - len(errores)}/{len(df_final)} registros válidos.")

    df_final.to_excel("salida_procesada.xlsx", index=False)
    with sqlite3.connect("videojuegos_analytics.db") as conn:
        df_final.to_sql("resenas_enriquecidas", conn, if_exists="replace", index=False)

    print("4. Pipeline finalizado con éxito. Archivos generados: salida_procesada.xlsx y videojuegos_analytics.db")

if __name__ == "__main__":
    ejecutar_pipeline()
