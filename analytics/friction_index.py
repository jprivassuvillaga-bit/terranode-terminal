import os
import pandas as pd
import numpy as np
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

class FrictionEngine:
    """
    Motor Cuantitativo de TerraNode.
    Calcula el Índice de Fricción Logística (IFL) cruzando datos físicos y financieros.
    """
    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        self.supabase: Client = create_client(url, key)

    def _calculate_maritime_stress(self) -> float:
        """
        Calcula el estrés físico (w2).
        Si la flota navega a menos de 10 nudos en promedio, hay fricción (congestión/clima).
        Retorna un puntaje de 0 a 100.
        """
        response = self.supabase.table("vw_fleet_telemetry").select("speed_knots").execute()
        
        if not response.data:
            return 50.0 # Valor neutral si no hay datos
            
        df = pd.DataFrame(response.data)
        avg_speed = df['speed_knots'].mean()
        
        # Lógica quant: 14 nudos = 0 estrés. 0 nudos = 100 estrés.
        # Función lineal inversa simple para el MVP
        stress = max(0, min(100, (14 - avg_speed) * (100 / 14)))
        
        print(f"[Engine] Velocidad Promedio: {avg_speed:.1f} kts -> Estrés Marítimo: {stress:.1f}/100")
        return stress

    def _calculate_price_acceleration(self) -> float:
        """
        Calcula la volatilidad del capital (w3).
        Mide el cambio porcentual reciente del precio del cobre.
        """
        response = self.supabase.table("commodity_prices") \
            .select("price_usd, observation_date") \
            .eq("commodity_id", "COPPER_GLOBAL") \
            .order("observation_date", desc=True).limit(2).execute()
            
        if not response.data or len(response.data) < 2:
            return 50.0

        # El más reciente está en el índice 0, el anterior en el 1
        current_price = response.data[0]['price_usd']
        prev_price = response.data[1]['price_usd']
        
        # Variación porcentual
        delta_pct = ((current_price - prev_price) / prev_price) * 100
        
        # Lógica quant: Un salto del >5% mensual es estrés extremo (100).
        stress = max(0, min(100, (delta_pct / 5.0) * 100))
        
        print(f"[Engine] Cambio Precio: {delta_pct:.2f}% -> Estrés Precio: {stress:.1f}/100")
        return stress
    
    def _calculate_inventory_deficit(self) -> float:
        """
        Calcula el estrés de inventario (w1).
        Compara el nivel actual con el promedio móvil de los últimos 5 años.
        Ignora los meses que aún no han sido publicados (NaN).
        """
        response = self.supabase.table("commodity_prices") \
            .select("inventory_proxy, observation_date") \
            .eq("commodity_id", "COPPER_GLOBAL") \
            .order("observation_date", desc=True).limit(60).execute()
            
        if not response.data or len(response.data) < 12:
            return 50.0 

        df = pd.DataFrame(response.data)
        
        # --- EL PARCHE DE LIMPIEZA ---
        # Borrar cualquier fila donde el inventario sea NaN (nulo)
        df_clean = df.dropna(subset=['inventory_proxy'])
        
        if df_clean.empty:
            return 50.0 # Si no hay datos válidos, retornamos neutral
        
        # Ahora sí, tomamos el dato VÁLIDO más reciente (que ahora estará en el índice 0)
        current_inv = df_clean['inventory_proxy'].iloc[0]
        avg_inv = df_clean['inventory_proxy'].mean()
        
        # Cálculo de déficit porcentual
        deficit_pct = ((avg_inv - current_inv) / avg_inv) * 100
        
        if deficit_pct <= 0:
            stress = 0.0 # Hay abundancia
        else:
            stress = min(100.0, (deficit_pct / 10.0) * 100)
            
        print(f"[Engine] Inventario: {current_inv:.1f} vs Promedio: {avg_inv:.1f} -> Estrés: {stress:.1f}/100")
        return stress

    def compute_ifl(self) -> float:
        print("⚙️ Calculando Índice de Fricción Logística (IFL)...")
        w1, w2, w3 = 0.40, 0.40, 0.20
        
        # --- AQUÍ ESTÁ LA MAGIA ---
        inventory_stress = self._calculate_inventory_deficit() 
        maritime_stress = self._calculate_maritime_stress()
        price_stress = self._calculate_price_acceleration()
        
        ifl_score = (w1 * inventory_stress) + (w2 * maritime_stress) + (w3 * price_stress)
        
        print(f"📊 IFL FINAL: {ifl_score:.2f} / 100")
        return round(ifl_score, 2)

if __name__ == "__main__":
    engine = FrictionEngine()
    engine.compute_ifl()