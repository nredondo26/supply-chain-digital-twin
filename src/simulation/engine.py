import mesa
import pandas as pd
from src.agents.entities import Supplier, Factory, Warehouse, Carrier

class SupplyChainModel(mesa.Model):
    """Modelo principal de la cadena de suministro."""
    def __init__(self, config=None):
        super().__init__()
        self.steps = 0
        self.running = True
        self.default_transport = "Sea"
        
        # Diccionarios para acceso rpido a nodos
        self.nodes = {}
        self.carriers = []
        
        # Configuracin inicial de ejemplo (Sector Electrnico)
        self.setup_network()
        
        # KPIs de Resiliencia y Eficiencia
        self.lost_production = 0
        self.delayed_shipments = 0
        self.fulfilled_orders = 0
        
        # KPIs Financieros
        self.total_revenue = 0
        self.total_transport_costs = 0
        self.total_storage_costs = 0
        self.sale_price = 1000 # $1000 por orden completada
        
        # Configuracin Chaos Engine
        self.chaos_enabled = False
        self.chaos_intensity = 0.05 # 5% de probabilidad por paso
        
        # Recoleccin de datos
        self.datacollector = mesa.DataCollector(
            model_reporters={
                "Total Inventory": self.get_total_inventory,
                "Active Shipments": self.get_active_shipments,
                "Lost Production": lambda m: m.lost_production,
                "Net Profit": lambda m: m.total_revenue - (m.total_transport_costs + m.total_storage_costs)
            }
        )

    def reset_network(self):
        """Limpia todos los nodos y agentes para una nueva configuracin."""
        self.nodes = {}
        self.carriers = []
        self.agents.remove(self.agents) # Limpiar AgentSet de Mesa 3.0
        self.steps = 0
        self.lost_production = 0
        self.delayed_shipments = 0
        self.fulfilled_orders = 0

    def setup_network(self):
        # 1. Proveedores Globales (Materia Prima / Chips)
        s1 = Supplier(self, [114.05, 22.54], "Shenzhen Tech", 60) # Shenzhen
        s2 = Supplier(self, [106.66, 10.76], "Ho Chi Minh Raw", 40) # Vietnam
        s3 = Supplier(self, [13.40, 52.52], "Berlin Precision", 30) # Alemania
        
        for s in [s1, s2, s3]: self.add_node(s)
        
        # 2. Fbricas de Ensamblaje (Nodos intermedios)
        f1 = Factory(self, [-100.31, 25.68], "Monterrey Hub", 100) # Mxico
        f2 = Factory(self, [9.18, 48.77], "Stuttgart Assembly", 80) # Alemania
        f3 = Factory(self, [-46.63, -23.55], "Sao Paulo Mfg", 50) # Brasil
        
        for f in [f1, f2, f3]: self.add_node(f)
        
        # 3. Centros de Distribucin Globales
        w1 = Warehouse(self, [-118.24, 34.05], "LA Distribution", 5000) # USA
        w2 = Warehouse(self, [4.47, 51.92], "Rotterdam Logistics", 3000) # Holanda
        w3 = Warehouse(self, [151.20, -33.86], "Sydney Hub", 2000) # Australia
        
        for w in [w1, w2, w3]: self.add_node(w)

    def add_node(self, agent):
        self.nodes[agent.unique_id] = agent

    def spawn_carrier(self, origin_id, dest_id, cargo_type, qty, transport_mode="Sea"):
        origin = self.nodes[origin_id]
        dest = self.nodes[dest_id]
        carrier = Carrier(self, origin, dest, cargo_type, qty, transport_mode)
        self.carriers.append(carrier)

    def toggle_node_status(self, node_id):
        if node_id in self.nodes:
            current = self.nodes[node_id].status
            self.nodes[node_id].status = "Blocked" if current == "Active" else "Active"

    def request_supplies(self, requester, cargo_type, qty, transport_mode=None):
        """Busca un proveedor para cumplir con la solicitud de reabastecimiento."""
        if transport_mode is None:
            transport_mode = self.default_transport
            
        if cargo_type == "raw":
            # Buscar proveedores de materia prima activos
            sources = [n for n in self.nodes.values() if isinstance(n, Supplier) and n.status == "Active"]
        else:
            # Buscar fbricas para producto terminado
            sources = [n for n in self.nodes.values() if isinstance(n, Factory) and n.status == "Active"]
            
        if sources:
            import random
            source = random.choice(sources) 
            if isinstance(source, Supplier) and source.inventory >= qty:
                self.spawn_carrier(source.unique_id, requester.unique_id, cargo_type, qty, transport_mode)
                source.inventory -= qty
                self.fulfilled_orders += 1
                self.total_revenue += self.sale_price
            elif isinstance(source, Factory) and source.finished_goods >= qty:
                self.spawn_carrier(source.unique_id, requester.unique_id, cargo_type, qty, transport_mode)
                source.finished_goods -= qty
                self.fulfilled_orders += 1
                self.total_revenue += self.sale_price

    def step(self):
        # Chaos Engine: Eventos aleatorios
        if self.chaos_enabled:
            import random
            if random.random() < self.chaos_intensity:
                # Bloquear un nodo aleatorio por sorpresa
                target_id = random.choice(list(self.nodes.keys()))
                self.toggle_node_status(target_id)
                print(f"CHAOS EVENT: Nodo {self.nodes[target_id].name} ha sido afectado!")

        # Cada paso, los proveedores producen
        for node in self.nodes.values():
            if isinstance(node, Supplier) and node.status == "Active":
                node.inventory += node.production_rate
            elif isinstance(node, Supplier) and node.status == "Blocked":
                self.lost_production += node.production_rate

        self.agents.shuffle_do("step")
        self.steps += 1
        self.datacollector.collect(self)
        
        # Limpiar transportistas que llegaron
        self.carriers = [c for c in self.carriers if not c.reached_destination]

    def get_total_inventory(self):
        return sum(getattr(n, 'inventory', 0) + getattr(n, 'finished_goods', 0) for n in self.nodes.values())

    def get_active_shipments(self):
        return len(self.carriers)
