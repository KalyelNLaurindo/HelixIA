# 🎮 HelixIA Mission Control

**Central de Controle da Pipeline de IA Auto-Evolutiva**

![Next.js](https://img.shields.io/badge/Next.js-14-black?style=for-the-badge&logo=next.js)
![TypeScript](https://img.shields.io/badge/TypeScript-5.5-blue?style=for-the-badge&logo=typescript)
![Material-UI](https://img.shields.io/badge/Material--UI-5.15-blue?style=for-the-badge&logo=mui)
![Status](https://img.shields.io/badge/Status-Production%20Ready-green?style=for-the-badge)

> **📖 Este é o README específico do front-end. Para documentação completa do projeto HelixIA, veja o [README principal](../README.md)**

Mission Control é a interface web moderna e elegante para monitorar e controlar toda a pipeline do HelixIA em tempo real. Construído com Material Design 3, oferece uma experiência de usuário premium com modo dark/light, notificações em tempo real e visualizações avançadas.

---

## 📋 Índice

- [Visão Geral](#-visão-geral)
- [Características](#-características)
- [Tecnologias](#-tecnologias)
- [Instalação](#-instalação)
- [Configuração](#-configuração)
- [Desenvolvimento](#-desenvolvimento)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Funcionalidades Detalhadas](#-funcionalidades-detalhadas)
- [Integração com Backend](#-integração-com-backend)
- [Deployment](#-deployment)
- [Troubleshooting](#-troubleshooting)

---

## 🎯 Visão Geral

Mission Control é o cockpit de comando do HelixIA. Projetado com foco em **precisão cirúrgica** e **visibilidade em tempo real**, permite que operadores monitorem e controlem todos os aspectos da pipeline de IA auto-evolutiva através de uma interface intuitiva e poderosa.

### Principais Benefícios

- 🎨 **Design Moderno**: Material Design 3 com tema elegante
- ⚡ **Performance**: Otimizado para grandes volumes de dados
- 🔄 **Tempo Real**: Atualizações instantâneas via WebSocket
- 📱 **Responsivo**: Funciona perfeitamente em desktop, tablet e mobile
- 🔐 **Seguro**: Autenticação e controle de acesso
- 📊 **Visualizações**: Gráficos interativos e dashboards informativos

---

## ✨ Características

### 🎨 Material Design 3
- Design flat e elegante seguindo as diretrizes do Google Material Design 3
- Paleta de cores otimizada para legibilidade
- Componentes acessíveis e responsivos
- Animações suaves e transições fluidas

### 🌓 Modo Dark/Light
- Alternância instantânea entre temas
- Persistência da preferência do usuário
- Cores otimizadas para ambos os modos
- Redução de fadiga visual

### 📊 Visualizações em Tempo Real
- Gráficos de performance evolutiva
- Métricas de treinamento (Loss, Perplexity)
- Status dos agentes em tempo real
- Histórico de ciclos da pipeline

### 🔔 Sistema de Notificações
- Notificações em tempo real via WebSocket
- Tipos de eventos:
  - `pipeline_started` - Pipeline iniciada
  - `pipeline_completed` - Pipeline completada com sucesso
  - `pipeline_failed` - Pipeline falhou ou foi rejeitada
  - `stage_changed` - Mudança de estágio
- Centro de notificações com contador de não lidas
- Marcar como lida e remover notificações

### 🔐 Autenticação
- Página de login elegante
- Proteção de rotas com AuthGuard
- Persistência de sessão
- Logout seguro

### 📤 Exportação de Dados
- **JSON**: Exportar dados completos do dashboard
- **CSV**: Exportar métricas de treinamento
- **PNG/SVG**: Exportar gráficos (preparado)

---

## 🛠️ Tecnologias

### Core
- **[Next.js 14](https://nextjs.org/)** - Framework React com App Router
- **[React 18](https://react.dev/)** - Biblioteca UI
- **[TypeScript 5.5](https://www.typescriptlang.org/)** - Tipagem estática

### UI & Styling
- **[Material-UI (MUI) 5.15](https://mui.com/)** - Componentes Material Design 3
- **[Emotion](https://emotion.sh/)** - CSS-in-JS para estilização
- **[Recharts](https://recharts.org/)** - Gráficos e visualizações

### State Management
- **[Zustand](https://zustand-demo.pmnd.rs/)** - Gerenciamento de estado global
- React Hooks nativos

### Comunicação
- **WebSocket** - Conexão em tempo real
- **Fetch API** - Requisições REST

### Utilitários
- **[date-fns](https://date-fns.org/)** - Manipulação de datas
- **[html2canvas](https://html2canvas.hertzen.com/)** - Exportação de gráficos

---

## 📦 Instalação

### Pré-requisitos

- **Node.js 18+** e npm
- Backend HelixIA rodando (API na porta 8000)

### Passos

1. **Navegar para o diretório**
   ```bash
   cd mission-control
   ```

2. **Instalar dependências**
   ```bash
   npm install
   ```

3. **Configurar variáveis de ambiente**
   
   Copie o arquivo de exemplo e configure:
   ```bash
   cp env.example .env.local
   ```
   
   Edite `.env.local` com suas configurações:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws/metrics
   ```
   
   Veja `env.example` para todas as opções disponíveis.

4. **Iniciar servidor de desenvolvimento**
   ```bash
   npm run dev
   ```

5. **Acessar a aplicação**
   
   Abra [http://localhost:3000](http://localhost:3000)

---

## ⚙️ Configuração

### Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `NEXT_PUBLIC_API_URL` | URL da API REST | `http://localhost:8000` |
| `NEXT_PUBLIC_WS_URL` | URL do WebSocket | `ws://localhost:8000/ws/metrics` |

### Configuração do Tema

O tema pode ser customizado em `lib/theme.ts`. As cores seguem o Material Design 3:

- **Primary**: Verde neon (#00ff9d) no modo dark
- **Secondary**: Roxo neon (#bd00ff) no modo dark
- **Error**: Vermelho neon (#ff0055)
- **Background**: Preto profundo (#0a0a0a) no modo dark

---

## 🚀 Desenvolvimento

### Scripts Disponíveis

```bash
npm run dev      # Desenvolvimento
npm run build    # Build de produção
npm start        # Servidor de produção
npm run lint     # ESLint
```

### Estrutura do Projeto

```
mission-control/
├── app/                    # Next.js App Router
│   ├── page.tsx           # Dashboard (página inicial)
│   ├── login/             # Página de autenticação
│   ├── pipeline/          # Pipeline Viewer
│   ├── datasets/          # Dataset Center
│   ├── models/            # Model Center
│   ├── training/          # Training Monitor
│   ├── logs/              # Log Explorer
│   ├── layout.tsx         # Layout raiz
│   └── globals.css        # Estilos globais
├── components/            # Componentes React
│   ├── Layout.tsx         # Layout principal com sidebar
│   ├── ThemeProvider.tsx  # Provedor de tema MUI
│   ├── AuthGuard.tsx      # Proteção de rotas
│   └── NotificationCenter.tsx # Centro de notificações
├── hooks/                 # Custom Hooks
│   └── useWebSocket.ts    # Hook para WebSocket
├── lib/                   # Utilitários e configurações
│   ├── theme.ts           # Configuração do tema MD3
│   ├── api.ts             # Cliente REST API
│   ├── websocket.ts       # Cliente WebSocket
│   └── export.ts          # Funções de exportação
└── store/                 # Estado global (Zustand)
    ├── themeStore.ts      # Estado do tema
    ├── pipelineStore.ts   # Estado da pipeline
    ├── authStore.ts       # Estado de autenticação
    └── notificationStore.ts # Estado de notificações
```

### Adicionando uma Nova Página

1. Criar arquivo em `app/nova-pagina/page.tsx`
2. Importar e usar o componente `Layout`
3. Adicionar rota no menu em `components/Layout.tsx`

### Adicionando um Novo Componente

1. Criar arquivo em `components/NovoComponente.tsx`
2. Usar TypeScript com tipos apropriados
3. Seguir padrões do Material Design 3
4. Adicionar testes se necessário

---

## 📱 Funcionalidades Detalhadas

### 1. Dashboard (`/`)

A "sala de guerra" do sistema, fornecendo visão geral completa:

- **Status da Pipeline**
  - Estágio atual (idle, hunting, processing, training, evaluating, deciding)
  - Ciclos completos
  - Ciclo ativo (se houver)
  - Estado (pausado, parado, rodando)

- **Controles da Pipeline**
  - Botão Iniciar - Inicia um novo ciclo
  - Botão Pausar/Retomar - Pausa ou retoma a execução
  - Botão Parar - Para a pipeline completamente
  - Botão Atualizar - Atualiza dados manualmente

- **Gráfico de Performance Evolutiva**
  - Visualização dos ciclos executados
  - Número de estágios por ciclo
  - Tendência de evolução

- **Exportação**
  - Exportar dados completos em JSON
  - Inclui status, estado da pipeline e histórico

### 2. Pipeline Viewer (`/pipeline`)

Visualização em tempo real do fluxo de processamento:

- **Visualização dos 6 Agentes**
  - Hunter → Alchemist → Smith → Trainer → Critic → Loopmaster
  - Cada agente exibe:
    - Ícone e nome
    - Descrição
    - Status (Operacional/Inativo)
    - Indicador visual quando ativo
    - Barra de progresso quando em execução

- **Informações do Estágio Atual**
  - Nome do estágio
  - Informações do ciclo ativo
  - Estágios executados

- **Atualização Automática**
  - Atualiza a cada 3 segundos
  - WebSocket para atualizações instantâneas

### 3. Dataset Center (`/datasets`)

Gerenciamento visual de datasets:

- **Cards de Resumo**
  - Total de datasets
  - Tamanho total
  - Arquivos totais
  - Dados processados

- **Tabela de Datasets**
  - Nome e tipo (Raw/Processed)
  - Tamanho formatado (MB/GB)
  - Número de arquivos
  - Caminho completo
  - Chips coloridos para identificação

- **Atualização Automática**
  - Atualiza a cada 10 segundos

### 4. Model Center (`/models`)

Gerenciamento do ciclo de vida dos modelos:

- **Cards de Resumo**
  - Total de modelos
  - Tamanho total
  - Modelo mais recente

- **Tabela de Modelos**
  - Nome e versão
  - Tamanho formatado
  - Data de criação
  - Caminho de armazenamento
  - Botão de download (preparado)

- **Ordenação**
  - Ordenado por data de criação (mais recente primeiro)

### 5. Training Monitor (`/training`)

Monitoramento em tempo real do treinamento:

- **Status do Treinamento**
  - Indicador visual (Em Treinamento/Inativo)
  - Estágio atual
  - Batches processados

- **Gráficos em Tempo Real**
  - **Loss por Batch**: Gráfico de área mostrando a evolução do loss
  - **Perplexity por Batch**: Gráfico de linha mostrando perplexity
  - Atualização automática a cada 2 segundos

- **Exportação**
  - Exportar métricas em CSV
  - Formato: `training-metrics-YYYY-MM-DD.csv`

- **Estados**
  - Mostra métricas apenas quando em treinamento
  - Mensagem informativa quando inativo

### 6. Log Explorer (`/logs`)

Exploração avançada de logs do sistema:

- **Filtros Avançados**
  - Por Agente (Hunter, Alchemist, Smith, Trainer, Critic, Loopmaster)
  - Por Nível (Info, Warn, Error)
  - Por Ciclo

- **Tabela de Logs**
  - Timestamp formatado
  - Agente com chip
  - Nível com cor apropriada
  - Mensagem completa
  - ID do ciclo

- **Interface Intuitiva**
  - Filtros em card separado
  - Contador de logs filtrados
  - Mensagem quando nenhum log encontrado

---

## 🔌 Integração com Backend

### REST API

O front-end se conecta ao backend FastAPI através de endpoints REST:

#### Endpoints Utilizados

- `GET /status` - Status do sistema
- `GET /pipeline/state` - Estado da pipeline
- `GET /pipeline/history` - Histórico de ciclos
- `POST /pipeline/start` - Iniciar pipeline
- `POST /pipeline/pause` - Pausar pipeline
- `POST /pipeline/resume` - Retomar pipeline
- `POST /pipeline/stop` - Parar pipeline
- `GET /models` - Listar modelos
- `GET /datasets` - Listar datasets
- `GET /agents/{agent}/status` - Status de agente

#### Cliente API

O cliente está em `lib/api.ts` e fornece métodos tipados para todos os endpoints.

### WebSocket

Conexão em tempo real para métricas e notificações:

- **Endpoint**: `ws://localhost:8000/ws/metrics`
- **Mensagens Recebidas**:
  - `metrics` - Métricas da pipeline
  - `notification` - Notificações de eventos
  - `ping` - Keep-alive

#### Implementação

- Cliente WebSocket em `lib/websocket.ts`
- Hook `useWebSocket` em `hooks/useWebSocket.ts`
- Reconexão automática em caso de falha
- Indicador visual de conexão no header

---

## 🚢 Deployment

### Build de Produção

```bash
# Criar build otimizado
npm run build

# Iniciar servidor de produção
npm start
```

### Variáveis de Ambiente de Produção

```env
NEXT_PUBLIC_API_URL=https://api.helixia.ai
NEXT_PUBLIC_WS_URL=wss://api.helixia.ai/ws/metrics
```

### Deploy em Vercel

1. Conectar repositório GitHub
2. Configurar variáveis de ambiente
3. Deploy automático em cada push

### Deploy em Docker

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

### Otimizações de Produção

- **Image Optimization**: Next.js otimiza imagens automaticamente
- **Code Splitting**: Carregamento sob demanda de páginas
- **Static Generation**: Páginas estáticas quando possível
- **Bundle Analysis**: Use `npm run build` para análise

---

## 🔧 Troubleshooting

### Problemas Comuns

#### WebSocket não conecta

**Sintoma**: Indicador mostra "Desconectado"

**Soluções**:
1. Verificar se o backend está rodando
2. Verificar URL do WebSocket em `.env.local`
3. Verificar CORS no backend
4. Verificar firewall/proxy

#### Erro 404 na API

**Sintoma**: Erros ao buscar dados

**Soluções**:
1. Verificar `NEXT_PUBLIC_API_URL`
2. Verificar se a API está acessível
3. Verificar logs do backend

#### Tema não persiste

**Sintoma**: Tema volta ao padrão após refresh

**Soluções**:
1. Verificar se localStorage está habilitado
2. Verificar console para erros
3. Limpar cache do navegador

#### Build falha

**Sintoma**: Erro durante `npm run build`

**Soluções**:
1. Verificar versão do Node.js (18+)
2. Limpar cache: `rm -rf .next node_modules`
3. Reinstalar: `npm install`
4. Verificar erros de TypeScript

---

## 📚 Recursos Adicionais

- [Documentação Next.js](https://nextjs.org/docs)
- [Material-UI Documentation](https://mui.com/)
- [Recharts Documentation](https://recharts.org/)
- [Zustand Documentation](https://github.com/pmndrs/zustand)

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o repositório
2. Crie uma branch para sua feature
3. Faça commit das mudanças
4. Abra um Pull Request

### Guidelines

- Seguir padrões de código existentes
- Adicionar testes quando apropriado
- Atualizar documentação
- Manter compatibilidade com TypeScript

---

## 📄 Licença

Este projeto faz parte do HelixIA e está sob a licença MIT.

---

## 🙏 Agradecimentos

- [Next.js](https://nextjs.org/) pela excelente framework
- [Material-UI](https://mui.com/) pelos componentes incríveis
- [Recharts](https://recharts.org/) pelas visualizações poderosas

---

**Desenvolvido com ❤️ para o HelixIA**
