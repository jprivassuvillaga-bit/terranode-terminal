import os
from supabase import create_client, Client
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

class SupabaseHandler:
    """
    Arquitecto de Persistencia para TerraNode.
    Maneja la conexión y el cargado de datos hacia Supabase.
    """
    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        
        if not url or not key:
            raise ValueError("❌ Faltan credenciales de Supabase en el .env")
            
        self.supabase: Client = create_client(url, key)

    def upload_dataframe(self, df: pd.DataFrame, table_name: str):
        """
        Convierte un DataFrame de Pandas a formato JSON y lo sube a la DB.
        """
        if df.empty:
            print("⚠️ El DataFrame está vacío. Nada que subir.")
            return

        # Convertir fechas a string para que JSON sea compatible
        df['observation_date'] = df['observation_date'].dt.strftime('%Y-%m-%d')
        df['ingested_at'] = df['ingested_at'].dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        # Transformar a lista de diccionarios (lo que Supabase entiende)
        data_to_insert = df.to_dict(orient='records')

        try:
            # Usamos 'upsert' para que si el dato ya existe (misma fecha), solo lo actualice
            response = self.supabase.table(table_name).upsert(
    data_to_insert, 
    on_conflict="observation_date, commodity_id"
).execute()
            print(f"✅ Éxito: Se han sincronizado {len(data_to_insert)} registros en {table_name}.")
            return response
        except Exception as e:
            print(f"❌ Error al subir a Supabase: {str(e)}")

if __name__ == "__main__":
    # Prueba rápida de conexión
    try:
        handler = SupabaseHandler()
        print("✅ Conexión con Supabase establecida correctamente.")
    except Exception as e:
        print(f"❌ Error de conexión: {e}")