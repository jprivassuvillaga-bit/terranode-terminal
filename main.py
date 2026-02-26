from prefect import flow, task
from data_ingestion.fred_ingestor import FredIngestor
from database.supabase_handler import SupabaseHandler
from data_ingestion.ais_simulator import FleetSimulator
from analytics.friction_index import FrictionEngine

# 1. Tarea: Extraer el capital y la materia (Con 2 reintentos si la API de FRED falla)
@task(retries=2, retry_delay_seconds=10, name="Ingesta Financiera (FRED)")
def update_financial_atoms():
    print("📡 Extrayendo datos macroeconómicos...")
    ingestor = FredIngestor()
    df = ingestor.get_copper_market_data()
    
    if not df.empty:
        df = df.rename(columns={'date': 'observation_date'})
        db = SupabaseHandler()
        db.upload_dataframe(df, "commodity_prices")
        print("✅ Datos financieros actualizados en Supabase.")
    else:
        print("⚠️ No se obtuvieron datos financieros.")

# 2. Tarea: Escanear el tráfico marítimo
@task(name="Ingesta Logística (AIS)")
def update_maritime_vectors():
    print("🚢 Ejecutando radar de flota minera...")
    simulator = FleetSimulator()
    simulator.generate_and_push_telemetry()
    print("✅ Posiciones de buques actualizadas.")

# 3. Tarea: Calcular el riesgo sistémico
@task(name="Cálculo del Motor Cuantitativo (IFL)")
def calculate_systemic_risk():
    print("🧠 Despertando el motor analítico...")
    engine = FrictionEngine()
    ifl_score = engine.compute_ifl()
    print(f"🎯 Índice de Fricción Logística actualizado: {ifl_score}")
    # Nota: En el futuro, podríamos guardar este ifl_score en una tabla histórica en Supabase

# --- EL FLUJO PRINCIPAL ---
@flow(name="TerraNode BaseLoad Flow", log_prints=True)
def run_terranode_pipeline():
    print("🚀 INICIANDO SECUENCIA TERRANODE...")
    
    # Ejecutamos las tareas en orden lógico
    update_financial_atoms()
    update_maritime_vectors()
    calculate_systemic_risk()
    
    print("🏁 SECUENCIA FINALIZADA CON ÉXITO.")

if __name__ == "__main__":
    run_terranode_pipeline()