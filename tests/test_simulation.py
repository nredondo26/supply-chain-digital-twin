from src.simulation.engine import SupplyChainModel

def run_test_simulation():
    print("Iniciando Simulacion de Prueba (Supply Chain Digital Twin)")
    model = SupplyChainModel()
    
    # 1. Correr 50 pasos en condiciones normales
    print("\n--- Fase 1: Operacion Normal (50 pasos) ---")
    for _ in range(50):
        model.step()
    
    print(f"Inventario Final: {model.get_total_inventory()}")
    print(f"Ordenes Completadas: {model.fulfilled_orders}")
    
    # 2. Simular Disrupcion (Bloquear Proveedor en Asia)
    print("\n--- Fase 2: Disrupcion - Bloqueo de Shenzhen Chips (50 pasos) ---")
    shenzhen_id = [n.unique_id for n in model.nodes.values() if "Shenzhen" in n.name][0]
    model.toggle_node_status(shenzhen_id)
    
    for _ in range(50):
        model.step()
        
    print(f"Produccion Perdida: {model.lost_production}")
    print(f"Envios Retrasados: {model.delayed_shipments}")
    print(f"Inventario tras crisis: {model.get_total_inventory()}")
    
    # 3. Recuperacion
    print("\n--- Fase 3: Recuperacion - Desbloqueo (50 pasos) ---")
    model.toggle_node_status(shenzhen_id)
    for _ in range(50):
        model.step()
    
    print(f"Ordenes Totales al final: {model.fulfilled_orders}")
    print("Prueba completada exitosamente.")

if __name__ == "__main__":
    run_test_simulation()
