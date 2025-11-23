# Scripts

Scripts utilitários para o HelixIA.

## init_data_layer.py

Inicializa a camada de dados, criando índices e estruturas necessárias.

```bash
python scripts/init_data_layer.py
```

Este script:
- Conecta a todos os backends (MongoDB, PostgreSQL, MinIO)
- Cria índices no MongoDB
- Verifica se as tabelas do PostgreSQL estão criadas
- Verifica se o bucket do MinIO existe

## Requisitos

Certifique-se de que os serviços estão rodando:

```bash
docker-compose up -d mongodb postgres minio
```

