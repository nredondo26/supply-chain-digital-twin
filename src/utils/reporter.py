import pandas as pd

class ResilienceReporter:
    """Genera informes comerciales sobre el impacto de las disrupciones."""
    
    @staticmethod
    def generate_summary(model):
        total_inv = model.get_total_inventory()
        lost_prod = model.lost_production
        fulfilled = model.fulfilled_orders
        delayed = model.delayed_shipments
        
        # Clculo de Impacto Econmico (Estimaciones)
        unit_value = 500 # $500 USD por unidad promedio
        lost_revenue = lost_prod * unit_value
        
        report = f"""
==================================================
        REPORTE DE RESILIENCIA LOGSTICA
==================================================

1. DESEMPEO OPERATIVO
---------------------------------
- rdenes Completadas: {fulfilled}
- Inventario en Red: {total_inv} unidades
- Envos Retrasados: {delayed}

2. IMPACTO DE DISRUPCIONES
---------------------------------
- Produccin Perdida: {lost_prod} unidades
- Impacto Econmico Est.: ${lost_revenue:,} USD

3. ANLISIS DE RIESGO
---------------------------------
"""
        if lost_prod > 0:
            report += "ALERTA: Se han detectado cuellos de botella crticos.\n"
            report += "RECOMENDACIN: Diversificar proveedores en Asia para reducir dependencia de Shenzhen.\n"
        else:
            report += "ESTADO: Cadena saludable. Sin interrupciones detectadas.\n"
            
        report += "\n=================================================="
        return report

    @staticmethod
    def save_report(content, filename="data/resilience_report.txt"):
        with open(filename, "w") as f:
            f.write(content)
        return filename
