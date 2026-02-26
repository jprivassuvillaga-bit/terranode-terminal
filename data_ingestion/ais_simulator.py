import os
import random
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

class FleetSimulator:
    """
    Simulador de Telemetría AIS para TerraNode.
    Genera posiciones geográficas y velocidades ficticias pero realistas
    para buques de carga de cobre en el Pacífico Sur.
    """
    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY") # Usar Service Role Key
        if not url or not key:
            raise ValueError("❌ Faltan credenciales de Supabase en el .env")
        
        self.supabase: Client = create_client(url, key)
        
        # Flota virtual de TerraNode
        self.vessels = [
            "Atacama Miner",
            "Valparaiso Express",
            "Pacific Copper",
            "Andean Bulk",
            "Humboldt Carrier"
        ]
        
        # Coordenadas base (cerca de los puertos de Antofagasta, Iquique, Matarani)
        self.base_zones = [
            {"lat": -23.6, "lon": -70.8}, # Mar adentro de Antofagasta
            {"lat": -20.2, "lon": -70.5}, # Mar adentro de Iquique
            {"lat": -17.5, "lon": -72.4}  # Mar adentro de Matarani
        ]

    def generate_and_push_telemetry(self):
        print("🚢 Iniciando radar AIS (Simulación)...")
        
        for vessel in self.vessels:
            # 1. Elegir una zona base al azar
            zone = random.choice(self.base_zones)
            
            # 2. Añadir "ruido" geográfico para esparcir los barcos en el mar
            # offset de aprox 10-50 km
            lat_offset = random.uniform(-0.5, 0.5)
            lon_offset = random.uniform(-0.5, 0.5)
            
            current_lat = zone["lat"] + lat_offset
            current_lon = zone["lon"] + lon_offset
            
            # 3. Generar velocidad aleatoria (Nudos)
            # Menos de 5 nudos = Atascado/Fondeado, Más de 10 = Navegando bien
            speed = round(random.uniform(0.0, 14.5), 1)
            
            # 4. Formatear para PostGIS (WKT)
            location_wkt = f"POINT({current_lon} {current_lat})"
            
            payload = {
                "vessel_name": vessel,
                "cargo_type": "COPPER",
                "speed_knots": speed,
                "location": location_wkt
            }
            
            try:
                # Insertar en la tabla
                self.supabase.table("fleet_telemetry").insert(payload).execute()
                print(f"📡 Señal captada: {vessel} | Vel: {speed}kts | Pos: [{current_lat:.2f}, {current_lon:.2f}]")
            except Exception as e:
                print(f"❌ Error al transmitir telemetría de {vessel}: {e}")

if __name__ == "__main__":
    simulator = FleetSimulator()
    
    # Inyectar una ronda de posiciones
    simulator.generate_and_push_telemetry()
    print("✅ Escaneo del Pacífico Sur completado.")