# Ecosistema de Datos Híbrido e IA Predictiva para Retail a Gran Escala
## Challenge Técnico Avanzado (Nivel IC4 / Senior Data Platforms & AI)

![Presentación de la Arquitectura - Ecosistema de Datos Híbrido e IA](architecture/diagrams/presentation.png)
---

## 1. Resumen Ejecutivo y Enfoque Estratégico

Este repositorio contiene la implementación de nivel de producción de una plataforma unificada de datos e Inteligencia Artificial Generativa diseñada para la industria del retail masivo.

El sistema resuelve el procesamiento analítico de flujos masivos de datos históricos y su posterior democratización mediante interfaces conversacionales (Enterprise Chatbot / RAG). Esto permite a directores regionales y gerentes de tienda auditar el rendimiento comercial y consultar políticas operativas complejas en lenguaje natural, eliminando silos de información.

La solución ha sido diseñada bajo estrictos criterios corporativos vigentes en 2026: **Gobernanza de Datos (Data Governance)**, **Eficiencia Financiera (FinOps)** y arquitecturas ágiles **Zero-Infrastructure / Serverless** con un enfoque de portabilidad multinube (OCI / AWS / GCP).

---

## 2. Arquitectura de la Solución y Flujo de Componentes

La arquitectura desacoplada se compone de tres fases críticas integradas de extremo a extremo:

```text
[Fase 1: Ingesta y MPP]
        │
        ▼
Apache Spark Local
        │
        ▼
.parquet particionados (fecha)

[Fase 2: Gobernanza]
        │
        ▼
Security Mask Middleware
        │
        ▼
Anonimización de Datos Sensibles

[Fase 3: IA & RAG]
        │
        ▼
RAG Orchestrator
        │
        ▼
Consulta Híbrida (Qdrant REST + Pandas Engine)
```

### Capa de Ingesta y Cómputo Elástico (Fase 1)
Procesa tickets históricos masivos mediante un motor distribuido masivamente paralelo (MPP). Localmente se ejecuta sobre PySpark optimizado para Windows 11, persistiendo la información mediante particionamiento físico en formato columnar Apache Parquet organizado jerárquicamente por fecha y tienda. En producción se escala hacia OCI Data Flow.

### Middleware de Seguridad (Fase 2)
Filtro estricto de gobernanza de datos empresariales. Intercepta los datasets analíticos procesados para enmascarar y anonimizar variables sensibles e identificadores críticos antes de exponerlos a cualquier capa cognitiva.

### Orquestador RAG e Inteligencia Conversacional (Fase 3)

#### Búsqueda Semántica
Segmentación inteligente (Chunking) mediante `RecursiveCharacterTextSplitter` y vectorización matemática indexada en la base de datos vectorial Qdrant desplegada sobre Docker.

#### Búsqueda Analítica Local
Motor de inferencia rápida sobre Pandas/PyArrow que lee en caliente las particiones Parquet generadas por Spark para extraer métricas agregadas.

---

## 3. Estructura del Repositorio de Código

```text
retail_mpp_ai_challenge/
├── .github/
│   └── workflows/
│       └── ci_cd_pipeline.yml
├── architecture/
│   └── diagrams/
├── data_output/
│   ├── processed_analytics/
│   └── secure_analytics/
├── data_pipeline/
│   ├── scripts/
│   │   └── process_transactions.py
│   └── tests/
│       ├── test_pipeline.py
│       └── test_execution_log.txt
├── ai_engine/
│   ├── config/
│   │   └── llm_config.yaml
│   └── src/
│       ├── ingestor.py
│       ├── rag_orchestrator.py
│       └── security_mask.py
├── docs/
│   ├── manual_politicas.pdf
│   └── reporte_challenge_oracle.pdf
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 4. Matriz de Equivalencia de Componentes (Estrategia Multi-Cloud / OCI)

| Capa Funcional | Estándar de Mercado | Equivalencia OCI | Impacto Estratégico |
|----------------|---------------------|------------------|---------------------|
| Procesamiento MPP | Databricks / AWS EMR | OCI Data Flow | Cómputo Serverless y reducción de costos operativos |
| Repositorio Analítico | Snowflake / BigQuery | Oracle ADW | Tuning automático y optimización SQL |
| Base de Datos Vectorial | Pinecone / Milvus | Oracle Database 23ai | RAG y consultas relacionales unificadas |
| Modelos Fundacionales | OpenAI / Claude | OCI Generative AI | Soberanía de datos corporativos |

---

## 5. Resiliencia y Solución de Desafíos en Entornos Windows 11

### Aislamiento del Motor RAG frente a Fallas de Enlace (WinError 1114 Bypass)

Para mitigar bloqueos de vinculación dinámica provocados por PyTorch bajo Windows 11, se rediseñó el componente `rag_orchestrator.py`, reemplazando dependencias problemáticas por un codificador matemático puro ejecutado en CPU.

### Exposición y Monitoreo de la Base de Datos Vectorial (Qdrant Docker Engine)

Qdrant corre dentro de Docker exponiendo la API REST en:

```text
http://localhost:6333
```

La validación visual de colecciones se realiza mediante Swagger UI y herramientas externas compatibles con Qdrant.

---

## 6. Acceso a Documentación Interna y Reportes de Evidencia

### Documento de Defensa Técnica Estratégica (PDF)

```
ai_engine/docs/reporte.pdf
```

### Captura de la Infraestructura Vectorial Activa

```
architecture/diagrams/images.png
```

### Logs de Ejecución de la Consola Híbrida

```
data_pipeline/tests/test_execution_log.txt
```

---

## 7. Instrucciones de Ejecución y Pruebas

### Inicialización del Contenedor de Qdrant

```
docker-compose up -d
```

### Ejecución del Motor Híbrido Conversacional

```
python ai_engine/src/rag_orchestrator.py
```

---

## Ejemplos de Consultas Soportadas

### Contexto de Políticas (Búsqueda Vectorial REST)

**Pregunta:**

```
¿Qué pasa si nos quedamos sin stock de lácteos en la sucursal?
```

**Respuesta:**

El motor consulta semánticamente Qdrant y recupera fragmentos relevantes del manual corporativo.

### Contexto Transaccional (Escaneo de Parquet de Spark)

**Pregunta:**

```
¿Cuántas transacciones totales se guardaron en los archivos parquet?
```

**Respuesta:**

```
El motor detecta una intención analítica, abre los archivos Parquet particionados y devuelve los conteos consolidados por fecha.
```