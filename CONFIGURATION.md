# 🔧 Guia de Configuração - HelixIA

Este documento detalha todas as variáveis de ambiente e configurações disponíveis no HelixIA.

---

## 📋 Índice

- [Backend Configuration](#backend-configuration)
- [Front-end Configuration](#front-end-configuration)
- [Database Configuration](#database-configuration)
- [Security Configuration](#security-configuration)
- [Production Setup](#production-setup)

---

## Backend Configuration

### Arquivo: `.env` (root do projeto)

Copie `env.example` para `.env`:

```bash
cp env.example .env
```

### Variáveis de API

| Variável | Descrição | Padrão | Obrigatório |
|----------|-----------|--------|-------------|
| `HELIX_API_HOST` | Host da API | `0.0.0.0` | Não |
| `HELIX_API_PORT` | Porta da API | `8000` | Não |

### Variáveis de Banco de Dados

| Variável | Descrição | Padrão | Obrigatório |
|----------|-----------|--------|-------------|
| `DATABASE_URL` | URL do PostgreSQL | `postgresql://helixia:dev_password@localhost:5432/helixia_db` | Sim |
| `MONGODB_URL` | URL do MongoDB | `mongodb://localhost:27017/` | Sim |

**Formato PostgreSQL:**
```
postgresql://[user]:[password]@[host]:[port]/[database]
```

**Formato MongoDB:**
```
mongodb://[host]:[port]/
# Ou com autenticação:
mongodb://[user]:[password]@[host]:[port]/
```

### Variáveis de Object Storage (MinIO/S3)

| Variável | Descrição | Padrão | Obrigatório |
|----------|-----------|--------|-------------|
| `MINIO_ENDPOINT` | Endpoint do MinIO/S3 | `localhost:9000` | Sim |
| `MINIO_ACCESS_KEY` | Access Key | `minioadmin` | Sim |
| `MINIO_SECRET_KEY` | Secret Key | `minioadmin` | Sim |
| `MINIO_SECURE` | Usar HTTPS | `false` | Não |

**Para AWS S3:**
```env
MINIO_ENDPOINT=s3.amazonaws.com
MINIO_ACCESS_KEY=your-aws-access-key
MINIO_SECRET_KEY=your-aws-secret-key
MINIO_SECURE=true
```

### Variáveis de Message Broker

| Variável | Descrição | Padrão | Obrigatório |
|----------|-----------|--------|-------------|
| `REDIS_URL` | URL do Redis | `redis://localhost:6379/0` | Sim |

**Formato:**
```
redis://[host]:[port]/[database]
# Ou com senha:
redis://:[password]@[host]:[port]/[database]
```

### Variáveis de Logging

| Variável | Descrição | Padrão | Obrigatório |
|----------|-----------|--------|-------------|
| `HELIX_LOG_LEVEL` | Nível de log (DEBUG, INFO, WARNING, ERROR) | `INFO` | Não |
| `HELIX_LOG_DIR` | Diretório para logs | `logs` | Não |

### Variáveis de Pipeline

| Variável | Descrição | Padrão | Obrigatório |
|----------|-----------|--------|-------------|
| `HELIX_MAX_CYCLES` | Número máximo de ciclos | `10` | Não |
| `HELIX_AUTO_DEPLOY` | Deploy automático de modelos | `false` | Não |

### Variáveis de Segurança

| Variável | Descrição | Padrão | Obrigatório |
|----------|-----------|--------|-------------|
| `JWT_SECRET_KEY` | Chave secreta para JWT | `your-secret-key...` | **Sim (Produção)** |

**⚠️ IMPORTANTE**: Gere uma chave segura para produção:

```bash
# Linux/Mac
openssl rand -hex 32

# Ou use Python
python -c "import secrets; print(secrets.token_hex(32))"
```

### Variáveis de APIs Externas (Opcional)

| Variável | Descrição | Obrigatório |
|----------|-----------|-------------|
| `SERPER_API_KEY` | API key do Serper (busca) | Não |
| `BING_SEARCH_API_KEY` | API key do Bing Search | Não |
| `GOOGLE_SEARCH_API_KEY` | API key do Google Search | Não |

---

## Front-end Configuration

### Arquivo: `.env.local` (mission-control/)

Copie `env.example` para `.env.local`:

```bash
cd mission-control
cp env.example .env.local
```

### Variáveis de API

| Variável | Descrição | Padrão | Obrigatório |
|----------|-----------|--------|-------------|
| `NEXT_PUBLIC_API_URL` | URL da API REST | `http://localhost:8000` | Sim |
| `NEXT_PUBLIC_WS_URL` | URL do WebSocket | `ws://localhost:8000/ws/metrics` | Sim |

**Para Produção:**
```env
NEXT_PUBLIC_API_URL=https://api.helixia.ai
NEXT_PUBLIC_WS_URL=wss://api.helixia.ai/ws/metrics
```

**Nota**: Variáveis que começam com `NEXT_PUBLIC_` são expostas ao cliente. Não coloque secrets aqui!

---

## Database Configuration

### PostgreSQL

**Criar banco de dados:**
```sql
CREATE DATABASE helixia_db;
CREATE USER helixia WITH PASSWORD 'dev_password';
GRANT ALL PRIVILEGES ON DATABASE helixia_db TO helixia;
```

**Via Docker:**
```bash
docker-compose up -d postgres
```

### MongoDB

**Via Docker:**
```bash
docker-compose up -d mongodb
```

**Criar usuário (opcional):**
```javascript
use admin
db.createUser({
  user: "helixia",
  pwd: "password",
  roles: [{ role: "readWrite", db: "helixia" }]
})
```

### MinIO

**Via Docker:**
```bash
docker-compose up -d minio
```

**Acessar Console:**
- URL: http://localhost:9001
- Usuário: `minioadmin`
- Senha: `minioadmin`

---

## Security Configuration

### JWT Secret Key

**Desenvolvimento:**
```env
JWT_SECRET_KEY=dev-secret-key-change-in-production
```

**Produção:**
```env
# Gere uma chave segura
JWT_SECRET_KEY=<gerado-com-openssl-rand-hex-32>
```

### CORS Configuration

Atualmente configurado para aceitar todas as origens (`*`). Para produção, configure:

```python
# Em api/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

E no `.env`:
```env
CORS_ORIGINS=http://localhost:3000,https://helixia.ai
```

---

## Production Setup

### Checklist de Produção

- [ ] ✅ Gerar `JWT_SECRET_KEY` seguro
- [ ] ✅ Configurar `CORS_ORIGINS` restritivo
- [ ] ✅ Usar senhas fortes para bancos de dados
- [ ] ✅ Configurar HTTPS (MinIO_SECURE=true)
- [ ] ✅ Usar S3 real ou MinIO com TLS
- [ ] ✅ Configurar backups automáticos
- [ ] ✅ Configurar monitoramento
- [ ] ✅ Configurar rate limiting
- [ ] ✅ Revisar permissões de arquivos

### Exemplo de `.env` para Produção

```env
# API
HELIX_API_HOST=0.0.0.0
HELIX_API_PORT=8000

# Databases (com senhas fortes)
DATABASE_URL=postgresql://helixia:STRONG_PASSWORD@db.helixia.ai:5432/helixia_db
MONGODB_URL=mongodb://helixia:STRONG_PASSWORD@mongo.helixia.ai:27017/

# S3 (produção)
MINIO_ENDPOINT=s3.amazonaws.com
MINIO_ACCESS_KEY=AKIA...
MINIO_SECRET_KEY=...
MINIO_SECURE=true

# Redis
REDIS_URL=redis://:STRONG_PASSWORD@redis.helixia.ai:6379/0

# Security
JWT_SECRET_KEY=<gerado-com-openssl>
CORS_ORIGINS=https://helixia.ai,https://www.helixia.ai

# Logging
HELIX_LOG_LEVEL=WARNING
HELIX_PRODUCTION_MODE=true
```

### Exemplo de `.env.local` para Produção (Front-end)

```env
NEXT_PUBLIC_API_URL=https://api.helixia.ai
NEXT_PUBLIC_WS_URL=wss://api.helixia.ai/ws/metrics
```

---

## Troubleshooting

### Problemas Comuns

#### Erro de Conexão com PostgreSQL
```
Error: connection refused
```
**Solução**: Verifique se o PostgreSQL está rodando e se a URL está correta.

#### Erro de Conexão com MongoDB
```
Error: [Errno 111] Connection refused
```
**Solução**: Verifique se o MongoDB está rodando e se a porta está correta.

#### Erro de Autenticação JWT
```
Invalid authentication credentials
```
**Solução**: Verifique se `JWT_SECRET_KEY` está configurado corretamente.

#### CORS Error no Front-end
```
Access to fetch has been blocked by CORS policy
```
**Solução**: Configure `CORS_ORIGINS` no backend ou ajuste `allow_origins` em `api/main.py`.

---

## Referências

- [PostgreSQL Connection Strings](https://www.postgresql.org/docs/current/libpq-connect.html#LIBPQ-CONNSTRING)
- [MongoDB Connection Strings](https://www.mongodb.com/docs/manual/reference/connection-string/)
- [MinIO Configuration](https://min.io/docs/minio/linux/administration/configuration.html)
- [Next.js Environment Variables](https://nextjs.org/docs/basic-features/environment-variables)

