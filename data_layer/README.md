# HelixIA Data Layer

Camada de dados unificada para o HelixIA, gerenciando múltiplos backends de armazenamento.

## Arquitetura

O Data Layer utiliza três backends principais:

1. **MongoDB** - Logs, histórico, estados da pipeline (schema flexível)
2. **PostgreSQL** - Metadados, versões, usuários (schema rígido)
3. **MinIO/S3** - Arquivos pesados (datasets, modelos, checkpoints)

## Estrutura de Diretórios

```
data/
├── raw/              # Dados brutos coletados
├── processed/        # Dados processados e limpos
└── output/
    ├── models/       # Modelos treinados
    ├── checkpoints/  # Checkpoints de treinamento
    └── reports/      # Relatórios de avaliação
```

## Uso

### Inicialização

```python
from data_layer import DataManager

# Inicializar com configurações padrão (usa variáveis de ambiente)
data_manager = DataManager()

# Ou com configurações customizadas
data_manager = DataManager(
    mongodb_url="mongodb://localhost:27017/",
    postgres_url="postgresql://user:pass@localhost:5432/helixia_db",
    minio_endpoint="localhost:9000",
    minio_access_key="minioadmin",
    minio_secret_key="minioadmin"
)

# Conectar a todos os backends
data_manager.connect_all()
```

### Context Manager

```python
with DataManager() as dm:
    # Salvar ciclo da pipeline
    cycle_id = dm.save_pipeline_cycle({
        "cycle_id": "cycle_001",
        "started_at": "2025-01-15T10:00:00Z",
        "status": "running"
    })
    
    # Salvar log
    log_id = dm.save_log(
        agent="hunter",
        level="info",
        message="Dados coletados com sucesso",
        cycle_id="cycle_001"
    )
    
    # Registrar modelo
    model_id = dm.register_model(
        name="llama2_finetuned",
        version="v1",
        architecture="Llama-2-7b",
        size_mb=14000.0,
        path="/data/output/models/llama2_finetuned_v1"
    )
    
    # Upload para MinIO
    object_name = dm.upload_to_storage(
        file_path="/data/output/models/model.bin",
        object_name="models/model_v1.bin"
    )
```

## MongoDB - Logs e Histórico

### Salvar Log

```python
from data_layer import MongoDBClient

with MongoDBClient() as mongo:
    log_id = mongo.insert_log(
        agent="trainer",
        level="info",
        message="Treinamento iniciado",
        cycle_id="cycle_001",
        metadata={"epoch": 1, "batch_size": 32}
    )
```

### Buscar Logs

```python
logs = mongo.get_logs(
    agent="trainer",
    level="error",
    cycle_id="cycle_001",
    limit=50
)
```

### Salvar Ciclo

```python
cycle_id = mongo.save_cycle({
    "cycle_id": "cycle_001",
    "started_at": "2025-01-15T10:00:00Z",
    "completed_at": "2025-01-15T12:00:00Z",
    "final_verdict": "approved",
    "stage_results": [...]
})
```

## PostgreSQL - Metadados

### Registrar Modelo

```python
from data_layer import PostgresClient

postgres = PostgresClient()
postgres.connect()

model_id = postgres.create_model_metadata(
    name="llama2_finetuned",
    version="v1",
    architecture="Llama-2-7b",
    size_mb=14000.0,
    path="/data/output/models/llama2_finetuned_v1",
    metadata={"parameters": 7000000000, "training_time": "24h"}
)
```

### Registrar Dataset

```python
dataset_id = postgres.create_dataset_metadata(
    name="python_coding",
    version="v1",
    type="processed",
    size_mb=500.0,
    file_count=10,
    path="/data/processed/python_coding_v1.jsonl",
    metadata={"record_count": 100000, "quality_score": 0.95}
)
```

### Buscar Metadados

```python
models = postgres.get_model_metadata(name="llama2_finetuned")
datasets = postgres.get_dataset_metadata()
```

## MinIO/S3 - Armazenamento de Arquivos

### Upload

```python
from data_layer import MinIOClient

with MinIOClient() as minio:
    # Upload de arquivo
    object_name = minio.upload_file(
        file_path="/data/output/models/model.bin",
        object_name="models/model_v1.bin"
    )
    
    # Upload de dados em memória
    data = b"binary data"
    object_name = minio.upload_data(
        data=data,
        object_name="data/example.bin"
    )
```

### Download

```python
# Download para arquivo
minio.download_file(
    object_name="models/model_v1.bin",
    file_path="/local/path/model.bin"
)

# Download para memória
data = minio.download_data("models/model_v1.bin")
```

### Listar Objetos

```python
objects = minio.list_objects(prefix="models/", recursive=True)
```

### URL Presignada

```python
url = minio.get_object_url("models/model_v1.bin", expires_seconds=3600)
```

## Convenções de Dados

### Nomenclatura

```python
from data_layer.schemas import DataConventions

# Arquivo de dados brutos
filename = DataConventions.raw_data_filename("web", "2025_01_15")
# Resultado: raw_web_2025_01_15.jsonl

# Arquivo de dados processados
filename = DataConventions.processed_data_filename("python_coding", "v1")
# Resultado: clean_python_coding_v1.jsonl

# Diretório de modelo
dirname = DataConventions.model_directory_name("llama2", "v1")
# Resultado: llama2_v1

# Checkpoint
checkpoint = DataConventions.checkpoint_filename(epoch=5, step=1000)
# Resultado: checkpoint_epoch_5_step_1000.pt
```

### Schemas

```python
from data_layer.schemas import JSONLRecord, DatasetMetadata, ModelMetadata

# Record JSONL
record = JSONLRecord(
    id="rec_001",
    text="Sample text",
    source="web",
    metadata={"url": "https://example.com"}
)

# Metadata de Dataset
dataset_meta = DatasetMetadata(
    name="python_coding",
    version="v1",
    type=DataType.PROCESSED,
    format=DataFormat.JSONL,
    size_mb=500.0,
    file_count=10,
    record_count=100000,
    path="/data/processed/python_coding_v1.jsonl"
)
```

## Variáveis de Ambiente

```env
# MongoDB
MONGODB_URL=mongodb://localhost:27017/

# PostgreSQL
DATABASE_URL=postgresql://helixia:dev_password@localhost:5432/helixia_db

# MinIO
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_SECURE=false
```

## Docker Compose

Os serviços estão configurados no `docker-compose.yml`:

- **MongoDB**: Porta 27017
- **PostgreSQL**: Porta 5432
- **MinIO**: Porta 9000 (API), 9001 (Console)

Para iniciar:

```bash
docker-compose up -d mongodb postgres minio
```

Acesse o console do MinIO em: http://localhost:9001
- Usuário: minioadmin
- Senha: minioadmin

## Testes

```python
# Testar conexões
from data_layer import DataManager

dm = DataManager()
results = dm.connect_all()
print(results)  # {'mongodb': True, 'postgres': True, 'minio': True}
```

