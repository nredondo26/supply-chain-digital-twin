import mesa
import random

class LogisticsAgent(mesa.Agent):
    """Clase base para todos los agentes de la cadena de suministro."""
    def __init__(self, model, pos, name):
        super().__init__(model)
        self.pos = pos
        self.name = name
        self.status = "Active" # Active o Blocked

class Supplier(LogisticsAgent):
    """Produce materia prima."""
    def __init__(self, model, pos, name, production_rate):
        super().__init__(model, pos, name)
        self.production_rate = production_rate
        self.inventory = 0

    def step(self):
        if self.status == "Blocked":
            return
        self.inventory += self.production_rate
        # Lgica de envo ser manejada por el motor de red

class Factory(LogisticsAgent):
    """Transforma materia prima en producto terminado."""
    def __init__(self, model, pos, name, capacity, reorder_point=200, order_qty=500):
        super().__init__(model, pos, name)
        self.capacity = capacity
        self.reorder_point = reorder_point
        self.order_qty = order_qty
        self.raw_material = 500 # Inventario inicial
        self.finished_goods = 0

    def step(self):
        if self.status == "Blocked":
            return
        
        # Lgica de Reabastecimiento
        if self.raw_material < self.reorder_point:
            self.model.request_supplies(self, "raw", self.order_qty)

        # Transformacin simple
        if self.raw_material > 0:
            produced = min(self.raw_material, self.capacity)
            self.raw_material -= produced
            self.finished_goods += produced

class Warehouse(LogisticsAgent):
    """Almacena y distribuye."""
    def __init__(self, model, pos, name, storage_limit, reorder_point=500, order_qty=1000):
        super().__init__(model, pos, name)
        self.storage_limit = storage_limit
        self.reorder_point = reorder_point
        self.order_qty = order_qty
        self.inventory = 1000 # Inventario inicial

    def step(self):
        if self.status == "Blocked":
            return
            
        # Lgica de Reabastecimiento
        if self.inventory < self.reorder_point:
            self.model.request_supplies(self, "finished", self.order_qty)
        
        # Costo de mantenimiento (Holding Cost)
        self.model.total_storage_costs += self.inventory * 0.1 # $0.1 por unidad por paso

class Carrier(mesa.Agent):
    """Mueve mercanca entre nodos."""
    def __init__(self, model, origin, destination, cargo_type, quantity, transport_mode="Sea"):
        super().__init__(model)
        self.origin = origin
        self.destination = destination
        self.pos = list(origin.pos) # Comienza en el origen
        self.cargo_type = cargo_type
        self.quantity = quantity
        self.reached_destination = False
        
        # Configuracin por modo de transporte
        self.transport_mode = transport_mode
        if transport_mode == "Air":
            self.speed = 3.0
            self.cost_per_step = 50.0 # Caro
        else: # Sea
            self.speed = 1.0
            self.cost_per_step = 10.0 # Econmico

    def step(self):
        if self.reached_destination:
            return

        # Acumular costos de transporte
        self.model.total_transport_costs += self.cost_per_step

        # Moverse hacia el destino (vector simple)
        target = self.destination.pos
        dx = target[0] - self.pos[0]
        dy = target[1] - self.pos[1]
        distance = (dx**2 + dy**2)**0.5

        if distance < self.speed:
            self.pos = list(target)
            self.reached_destination = True
            self.complete_delivery()
        else:
            self.pos[0] += (dx / distance) * self.speed
            self.pos[1] += (dy / distance) * self.speed

    def complete_delivery(self):
        # Lgica de entrega al inventario del destino
        if isinstance(self.destination, (Factory, Warehouse)):
            if self.cargo_type == "raw":
                self.destination.raw_material += self.quantity
            else:
                self.destination.inventory += self.quantity
        # El agente ser eliminado del scheduler por el modelo al terminar
