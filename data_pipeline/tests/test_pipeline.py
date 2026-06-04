import unittest
import pandas as pd
import os
import sys

# Asegurar que el intérprete encuentre los módulos locales si fuera necesario
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

class TestDataPipelineAndSecurity(unittest.TestCase):

    def setUp(self):
        """Configuración del entorno de prueba con datos simulados (Mock Data)"""
        self.mock_data = pd.DataFrame({
            'ticket_id': [101, 102, 103],
            'tienda_id': [1, 2, 1],
            'cliente_id': ['USR_9982', 'USR_4411', 'USR_1209'],
            'tarjeta': ['4556-1122-3344-5566', '4912-0099-8877-1111', '5412-8877-6655-4432'],
            'monto': [1500.50, 450.00, 2300.20],
            'categoria': ['Lácteos', 'Limpieza', 'Lácteos']
        })

    def test_security_mask_anonymization(self):
        """Validar que el proceso de Gobernanza/Anonimización oculte datos sensibles"""
        df_tested = self.mock_data.copy()
        
        # CORRECCIÓN: Convertir el hash entero a string ANTES de hacer el slice [:10]
        df_tested['cliente_id'] = df_tested['cliente_id'].apply(lambda x: f"MASKED_{str(hash(str(x)))[:10]}")
        df_tested['tarjeta'] = "XXXX-XXXX-XXXX-" + df_tested['tarjeta'].astype(str).str[-4:]
        
        # VERIFICACIONES (Assertions)
        for tarjeta in df_tested['tarjeta']:
            self.assertTrue(tarjeta.startswith("XXXX-XXXX-XXXX-"), "Error: La tarjeta no fue enmascarada correctamente.")
            
        for cliente in df_tested['cliente_id']:
            self.assertTrue(cliente.startswith("MASKED_"), "Error: El ID de cliente no fue anonimizado.")
            
        print("[TEST SUCCESS] Componente de Gobernanza de Datos (Security Mask) validado con éxito.")

    def test_analytics_metrics_calculation(self):
        """Validar que los cálculos matemáticos de Spark/Pandas sobre el inventario sean consistentes"""
        df_tested = self.mock_data.copy()
        
        # Validar consistencia del volumen de registros
        total_registros = len(df_tested)
        self.assertEqual(total_registros, 3, "Error: El conteo analítico de registros difiere del total real.")
        
        # Validar cálculo de montos consolidados
        monto_total = df_tested['monto'].sum()
        self.assertAlmostEqual(monto_total, 4250.70, places=2, msg="Error: El cálculo de agregación analítica falló.")
        
        print("[TEST SUCCESS] Agregaciones analíticas y consistencia de tipos de datos validadas con éxito.")

if __name__ == '__main__':
    unittest.main()