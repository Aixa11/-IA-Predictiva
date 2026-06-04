import os
import sys

# =========================================================================
# Seteamos de forma explícita HADOOP_HOME y el PATH para la JVM antes de iniciar Spark
os.environ["HADOOP_HOME"] = "C:\\src\\hadoop"
os.environ["PATH"] += os.pathsep + "C:\\src\\hadoop\\bin"

# Forzar a los Workers paralelos de Spark a apuntar al intérprete del venv actual
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

def init_spark():
    # Inicializa una sesión Spark optimizada localmente utilizando todos los cores
    spark = SparkSession.builder \
        .appName("Retail_MPP_Pipeline") \
        .master("local[*]") \
        .config("spark.sql.shuffle.partitions", "4") \
        .getOrCreate()
    return spark

def simulate_raw_data(spark):
    data = [
        ("T1001", "2026-06-01", "Lacteos", 150, 120),
        ("T1001", "2026-06-02", "Lacteos", 120, 95),
        ("T1002", "2026-06-01", "Bebidas", 500, 480),
        ("T1002", "2026-06-02", "Bebidas", 480, 440),
    ]
    columns = ["tienda_id", "fecha", "categoria", "stock_inicial", "stock_final"]
    return spark.createDataFrame(data, columns)

def process_analytics(df):
    # Lógica de cálculo analítico: Tasa de cambio de inventario porcentual
    df_transformed = df.withColumn(
        "tasa_cambio_inventario",
        ((F.col("stock_final") - F.col("stock_inicial")) / F.col("stock_inicial")) * 100
    )
    return df_transformed

def save_optimized(df, output_path):
    # Guardado optimizado en Parquet con particionamiento físico por fecha
    df.write \
        .mode("overwrite") \
        .partitionBy("fecha") \
        .parquet(output_path)
    print(f"\n=========================================================================")
    print(f"[SUCCESS] Datos analíticos particionados guardados en:\n{output_path}")
    print(f"=========================================================================")

if __name__ == "__main__":
    spark = init_spark()
    raw_df = simulate_raw_data(spark)
    analytics_df = process_analytics(raw_df)
    
    output_dir = os.path.abspath("./data_output/processed_analytics")
    save_optimized(analytics_df, output_dir)
    
    spark.stop()