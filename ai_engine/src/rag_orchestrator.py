import os
import glob
import pandas as pd
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

COLLECTION_NAME = "retail_policies"

# Inicializar cliente de Qdrant (Fallback seguro a memoria RAM integrado)
try:
    client = QdrantClient(host="localhost", port=6333, timeout=2)
    _ = client.get_collections()
    print("[DB] Conectado a Qdrant Server satisfactoriamente.")
except Exception:
    client = QdrantClient(":memory:")
    print("[DB] Qdrant inicializado en modo LOCAL MEMORY (Bypass de Docker/DLLs exitoso).")

# Reemplazo de SentenceTransformer por un vectorizador matemático puro de CPU
class PureCPUEncoder:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=384)
        self.is_fitted = False
        self.corpus = []

    def fit_corpus(self, texts):
        self.corpus = texts
        self.vectorizer.fit(texts)
        self.is_fitted = True

    def encode(self, text):
        if not self.is_fitted:
            # Fallback dinámico si no hay corpus pre-entrenado
            self.fit_corpus([text, "POLÍTICA DE REPOSICIÓN 2026 inventario de Lácteos"])
        
        vec = self.vectorizer.transform([text]).toarray()[0]
        # Normalizar o rellenar para cumplir con las dimensiones fijas (384) exigidas por Qdrant
        if len(vec) < 384:
            vec = np.pad(vec, (0, 384 - len(vec)), 'constant')
        return vec[:384].tolist()

encoder = PureCPUEncoder()

def init_vector_database():
    try:
        collections = client.get_collections().collections
        exists = any(c.name == COLLECTION_NAME for c in collections)
    except Exception:
        exists = False
    
    if not exists:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )
        print(f"[DB] Colección '{COLLECTION_NAME}' lista.")

def ingest_policy_document(text_content):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=150, chunk_overlap=20)
    chunks = text_splitter.split_text(text_content)
    
    # Entrenar nuestro encoder puramente matemático con los textos del dominio
    encoder.fit_corpus(chunks)
    
    points = []
    for idx, chunk in enumerate(chunks):
        vector = encoder.encode(chunk)
        points.append(PointStruct(
            id=idx,
            vector=vector,
            payload={"chunk_content": chunk, "source": "Manual_Logistica_2026"}
        ))
    
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"[INGEST] {len(points)} fragmentos vectorizados mediante CPU e indexados.")

def query_policies(user_query):
    """Busca normativas en la base de datos vectorial sin usar PyTorch"""
    query_vector = encoder.encode(user_query)
    search_result = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=2
    )
    
    print(f"\n[CONTESTACIÓN RAG - POLÍTICAS DEL RETAIL]")
    if not search_result:
        print(" -> No se encontró contexto relevante bajo la métrica CPU actual.")
    for hit in search_result:
        print(f" -> [Score Semántico {hit.score:.4f}]: {hit.payload['chunk_content']}")

def load_transactional_data():
    """Carga dinámica de los archivos Parquet particionados por Spark"""
    path_pattern = os.path.join("data_output", "processed_analytics", "fecha=*", "*.parquet")
    parquet_files = glob.glob(path_pattern)
    
    if not parquet_files:
        print("[WARN] No se encontraron archivos particionados de Spark en data_output/processed_analytics/.")
        return None
        
    try:
        df_list = [pd.read_parquet(f) for f in parquet_files]
        for file_path, df in zip(parquet_files, df_list):
            fecha_dir = os.path.basename(os.path.dirname(file_path))
            df['fecha'] = fecha_dir.replace('fecha=', '')
        
        full_df = pd.concat(df_list, ignore_index=True)
        print(f"[DATA] {len(full_df)} registros analíticos cargados desde las particiones de Spark.")
        return full_df
    except Exception as e:
        print(f"[ERROR] No se pudieron leer los archivos Parquet físicos: {e}")
        return None

def query_transactions(user_query, df):
    """Analizador rápido de intenciones para interrogar las transacciones de Spark"""
    if df is None or df.empty:
        print(" -> Motor analítico no disponible.")
        return

    query_lower = user_query.lower()
    print(f"\n[CONTESTACIÓN ENGINE - TRANSACCIONES ANALÍTICAS]")
    
    if "total" in query_lower or "cuántas" in query_lower or "cuantos" in query_lower:
        print(f" -> Cantidad total de registros procesados en el pipeline: {len(df)}")
        if 'fecha' in df.columns:
            print(f" -> Volumen consolidado por fecha:\n{df['fecha'].value_counts().to_string()}")
            
    elif "fecha" in query_lower or "dias" in query_lower or "días" in query_lower:
        fechas_disponibles = df['fecha'].unique() if 'fecha' in df.columns else []
        print(f" -> Fechas detectadas en los metadatos de almacenamiento: {list(fechas_disponibles)}")
        
    elif "columnas" in query_lower or "estructura" in query_lower or "campos" in query_lower:
        print(f" -> Campos disponibles en el esquema optimizado: {list(df.columns)}")
        
    else:
        print(" -> Consulta analítica general. Extrayendo muestra del dataset unificado:")
        print(df.head(5).to_string(index=False))

if __name__ == "__main__":
    init_vector_database()
    manual_procedimientos = (
        "POLÍTICA DE REPOSICIÓN 2026: Cuando el inventario de Lácteos caiga por debajo del 20%, "
        "el sistema generará una alerta automática de compra directa al distribuidor central. "
        "Las penalizaciones por quiebre de stock en góndola equivalen al 5% de la facturación diaria de la sucursal."
    )
    ingest_policy_document(manual_procedimientos)
    transactions_df = load_transactional_data()
    
    print("\n" + "="*60)
    print("  RAG & ANALYTICS ORCHESTRATOR - CONSOLA INTERACTIVA (MODO CPU SEGURO)")
    print("  Haz preguntas sobre políticas de stock o transacciones de Spark.")
    print("  (Escribe 'salir', 'exit' o 'quit' para terminar)")
    print("="*60)
    
    while True:
        try:
            user_input = input("\nTu pregunta > ").strip()
            if not user_input:
                continue
            if user_input.lower() in ['salir', 'exit', 'quit']:
                print("Desconectando el Orquestador de IA de forma segura. ¡Éxito!")
                break
            
            keywords_analiticas = ['transaccion', 'transacciones', 'parquet', 'registros', 'métrica', 'fechas', 'fecha', 'cuántas', 'cuantos', 'total', 'columnas', 'esquema']
            es_consulta_analitica = any(kw in user_input.lower() for kw in keywords_analiticas)
            
            if es_consulta_analitica:
                query_transactions(user_input, transactions_df)
            else:
                query_policies(user_input)
                
        except KeyboardInterrupt:
            print("\n\nInterrupción detectada. Cerrando de forma limpia.")
            break