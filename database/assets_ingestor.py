import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

class AssetsIngestor:
    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY") # Recuerda usar la Service Role Key
        self.supabase: Client = create_client(url, key)

    def seed_critical_ports(self):
        """
        Inserta los 3 puertos clave que mueven el ~40% del cobre mundial.
        """
        ports = [
            {
                "name": "Puerto de Antofagasta",
                "country": "Chile",
                "asset_type": "port",
                "importance_weight": 0.50, # El nodo más crítico
                "lat": -23.645, "lon": -70.398
            },
            {
                "name": "Puerto de Iquique",
                "country": "Chile",
                "asset_type": "port",
                "importance_weight": 0.30,
                "lat": -20.213, "lon": -70.152
            },
            {
                "name": "Puerto de Matarani",
                "country": "Perú",
                "asset_type": "port",
                "importance_weight": 0.20,
                "lat": -17.001, "lon": -72.103
            }
        ]

        for p in ports:
            # Convertimos lat/lon al formato WKT (Well-Known Text) que PostGIS entiende
            point_wkt = f"POINT({p['lon']} {p['lat']})"
            
            data = {
                "name": p["name"],
                "country": p["country"],
                "asset_type": p["asset_type"],
                "location": point_wkt,
                "importance_weight": p["importance_weight"]
            }

            try:
                self.supabase.table("physical_assets").upsert(data, on_conflict="name").execute()
                print(f"✅ Nodo registrado: {p['name']}")
            except Exception as e:
                print(f"❌ Error al registrar {p['name']}: {e}")

if __name__ == "__main__":
    ingestor = AssetsIngestor()
    ingestor.seed_critical_ports()