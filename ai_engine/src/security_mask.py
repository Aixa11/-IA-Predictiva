import os
import pandas as pd
import glob

def anonymize_and_persist():
    input_path = os.path.join("data_output", "processed_analytics", "fecha=*", "*.parquet")
    output_dir = os.path.join("data_output", "secure_analytics")
    
    parquet_files = glob.glob(input_path)
    if not parquet_files:
        print("[SECURITY] No se encontraron datos procesados para anonimizar.")
        return
        
    os.makedirs(output_dir, exist_ok=True)
    
    for file in parquet_files:
        # Leer el parquet original de Spark
        df = pd.read_parquet(file)
        
        # --- APLICAR MÁSCARA DE SEGURIDAD (FASE 2) ---
        # Ejemplo: Anonimizar ID de cliente o tarjetas si existieran
        if 'cliente_id' in df.columns:
            df['cliente_id'] = df['cliente_id'].apply(lambda x: f"MASKED_{hash(str(x))[:10]}")
        if 'tarjeta' in df.columns:
            df['tarjeta'] = "XXXX-XXXX-XXXX-" + df['tarjeta'].astype(str).str[-4:]
            
        # Guardar en la carpeta de analítica segura
        filename = os.path.basename(file)
        df.to_parquet(os.path.join(output_dir, f"secure_{filename}"), index=False)
        
    print(f"[SECURITY] Gobernaza aplicada. Datos anonimizados guardados en {output_dir}")

if __name__ == "__main__":
    anonymize_and_persist()