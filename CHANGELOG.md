# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

## [Unreleased]

### Added
- ✅ **Data Layer Integration**: MongoDB, PostgreSQL e MinIO totalmente integrados na API
- ✅ **JWT Authentication**: Autenticação completa com JWT no backend e front-end
- ✅ **User Management**: Sistema de usuários com roles (admin/user)
- ✅ **Protected Routes**: Rotas protegidas com autenticação e autorização por role
- ✅ **Logs Endpoint**: Endpoint `/logs` para buscar logs do MongoDB
- ✅ **Model Download**: Endpoint para download de modelos via MinIO
- ✅ **Health Check**: Endpoint `/health` com status de todos os serviços
- ✅ **Admin User Script**: Script para criar usuário admin padrão

### Changed
- 🔄 **API Endpoints**: Agora requerem autenticação (exceto `/auth/*` e `/health`)
- 🔄 **Front-end Auth**: Migrado de mock para JWT real
- 🔄 **Log Explorer**: Agora busca logs reais do MongoDB
- 🔄 **Model Download**: Implementado com URL presignada do MinIO

### Fixed
- 🐛 **Data Layer**: Fallback automático quando DBs não disponíveis
- 🐛 **Auth Guard**: Verificação assíncrona de token

### Security
- 🔒 **JWT Tokens**: Tokens com expiração de 24 horas
- 🔒 **Password Hashing**: Bcrypt para hash de senhas
- 🔒 **Role-based Access**: Controle de acesso por role

---

## [Alpha] - 2025-01-15

### Added
- ✅ Infrastructure setup (Docker, docker-compose)
- ✅ 6 Autonomous Agents (Hunter, Alchemist, Smith, Trainer, Critic, Loopmaster)
- ✅ FastAPI REST API
- ✅ WebSocket for real-time metrics
- ✅ Mission Control Front-end (Next.js + Material Design 3)
- ✅ Data Layer (MongoDB, PostgreSQL, MinIO)
- ✅ Complete documentation

---

## Legend

- ✅ Added
- 🔄 Changed
- 🐛 Fixed
- 🔒 Security
- ⚠️ Deprecated
- ❌ Removed

