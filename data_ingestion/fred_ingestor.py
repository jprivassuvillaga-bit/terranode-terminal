import os
import pandas as pd
from fredapi import Fred
from dotenv import load_dotenv
from typing import Optional

# Cargamos el entorno para que el sistema reconozca tu API Key
load_dotenv()

class FredIngestor:
    """
    Componente de Ingesta para TerraNode.
    Maneja la extracción y limpieza de datos macroeconómicos desde la FRED.
    """

    def __init__(self):
        self.api_key = os.getenv("FRED_API_KEY")
        if not self.api_key:
            raise ValueError("❌ No se encontró FRED_API_KEY. Revisa tu archivo .env")
        
        # Inicializamos el cliente oficial
        self.fred = Fred(api_key=self.api_key)

    def fetch_series(self, series_id: str, alias: str) -> pd.DataFrame:
        """
        Extrae una serie de tiempo por su ID y retorna un DataFrame limpio.
        """
        try:
            print(f"--- Iniciando extracción de: {series_id} ({alias}) ---")
            
            # Obtener datos brutos
            data = self.fred.get_series(series_id)
            
            if data.empty:
                print(f"⚠️ La serie {series_id} no retornó datos.")
                return pd.DataFrame()

            # Transformación inicial a DataFrame
            df = pd.DataFrame(data, columns=[alias])
            df.index.name = 'date'
            df = df.reset_index()

            # Limpieza básica: Eliminar nulos y asegurar tipos de datos
            df = df.dropna()
            df['date'] = pd.to_datetime(df['date'])
            
            print(f"✅ Ingesta exitosa: {len(df)} registros obtenidos.")
            return df

        except Exception as e:
            print(f"❌ Error crítico al extraer {series_id}: {str(e)}")
            return pd.DataFrame()

    def get_copper_market_data(self) -> pd.DataFrame:
        """
        Extrae Precio (PCOPPUSDM) y el Inventario Físico de Metales (A31STI).
        """
        # Extraer ambas series
        df_price = self.fetch_series('PCOPPUSDM', 'price_usd')
        
        # ---> AQUÍ ESTÁ EL CAMBIO (Nuevo Ticker) <---
        df_inv = self.fetch_series('A31STI', 'inventory_proxy') 
        
        if df_price.empty or df_inv.empty:
            return pd.DataFrame()

        # Unir ambas tablas usando la fecha (Inner Join)
        df_merged = pd.merge(df_price, df_inv, on='date', how='inner')
        
        # Añadir metadatos de TerraNode
        df_merged['commodity_id'] = 'COPPER_GLOBAL'
        df_merged['ingested_at'] = pd.Timestamp.utcnow()
            
        return df_merged
    

# --- Bloque de Prueba ---
if __name__ == "__main__":
    # Instanciamos nuestra clase
    ingestor = FredIngestor()
    
    # Extraemos el precio del cobre
    copper_df = ingestor.get_copper_market_data()
    
    if not copper_df.empty:
        print("\n--- Vista Previa de los Datos (TerraNode MVP) ---")
        print(copper_df.tail(10))
    else:
        print("El proceso falló. Revisa tu API Key y conexión.")