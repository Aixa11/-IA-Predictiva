import os
import sys
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

COLLECTION_NAME = "retail_policies"

def load_and_ingest():
    print("[INGESTOR] Iniciando o pipeline de ingestão de documentos...")

    # 1. Conectar ao Qdrant local rodando no Docker
    try:
        client = QdrantClient(host="localhost", port=6333, timeout=5)
        # Forçar uma chamada simples para validar se o Docker está respondendo
        client.get_collections()
        print("[DB] Conectado ao servidor Qdrant no Docker com sucesso.")
    except Exception as e:
        print(f"[DB ERROR] Não foi possível conectar ao Qdrant em localhost:6333.")
        print("[DB ERROR] Certifique-se de que o Docker Desktop e o contêiner estão ativos.")
        sys.exit(1)

    # 2. Base de conhecimento simulação/leitura
    # Em produção, aqui leríamos o arquivo PDF localizado em docs/manual_politicas.pdf
    manual_procedimientos = (
        "POLÍTICA DE REPOSICIÓN 2026: Cuando el inventario de Lácteos caiga por debajo del 20%, "
        "el sistema generará una alerta automática de compra directa al distribuidor central. "
        "Las penalizaciones por quiebre de stock en góndola equivalen al 5% de la facturación diaria de la sucursal. "
        "POLÍTICA DE LOGÍSTICA DE LIMPIEZA: Los productos de desinfección y limpieza deben almacenarse "
        "en la sección posterior del depósito, separados por un mínimo de 5 metros de cualquier tipo de alimento seco o fresco."
    )

    # 3. Segmentación Inteligente (Chunking) usando LangChain Splitters
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=150, chunk_overlap=20)
    chunks = text_splitter.split_text(manual_procedimientos)
    print(f"[PROCESS] Texto segmentado em {len(chunks)} fragmentos estruturados.")

    # 4. Inicializar o codificador matemático estável para CPU (Bypass de PyTorch/DLL)
    vectorizer = TfidfVectorizer(max_features=384)
    vectorizer.fit(chunks)

    # 5. Assegurar que a coleção exista no Qdrant com a dimensão configurada (384)
    collections = client.get_collections().collections
    exists = any(c.name == COLLECTION_NAME for c in collections)
    
    if not exists:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )
        print(f"[DB] Coleção '{COLLECTION_NAME}' criada com sucesso no Qdrant.")
    else:
        print(f"[DB] Coleção '{COLLECTION_NAME}' já existente. Atualizando pontos...")

    # 6. Vetorização e Carga dos pontos (Upsert)
    points = []
    for idx, chunk in enumerate(chunks):
        # Gerar vetor numérico puro
        vec = vectorizer.transform([chunk]).toarray()[0]
        
        # Ajustar tamanho do vetor para bater com a especificação de 384 dimensões do Qdrant
        if len(vec) < 384:
            vec = np.pad(vec, (0, 384 - len(vec)), 'constant')
        vector_list = vec[:384].tolist()

        # Estruturar o ponto com metadatos (Payload)
        points.append(PointStruct(
            id=idx + 100,  # Offset de ID para não colidir
            vector=vector_list,
            payload={
                "chunk_content": chunk, 
                "source": "Manual_Logistica_2026.pdf",
                "category": "Logística" if "inventario" in chunk.lower() else "Seguridad"
            }
        ))

    # Enviar ao Docker via API REST
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"[SUCCESS] {len(points)} vetores indexados com sucesso no banco de dados Qdrant!")

if __name__ == "__main__":
    load_and_ingest()