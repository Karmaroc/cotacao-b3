# B3 Cotações API

## Visão Geral

API de cotações em tempo real do mercado brasileiro construída com FastAPI e Yahoo Finance.

## Arquitetura

### Backend (FastAPI)
- **Framework**: FastAPI 0.95.2
- **Fonte de dados**: Yahoo Finance API (yfinance)
- **Linguagem**: Python 3.8+

### Frontend (Next.js)
- **Framework**: Next.js 16.1.6
- **UI**: Tailwind CSS + Heroicons
- **Linguagem**: TypeScript

## Endpoints

### GET `/`
Status da API
```bash
curl http://localhost:8000/
```

### GET `/health`
Health check
```bash
curl http://localhost:8000/health
```

### POST `/quote`
Obter cotação de um ativo
```bash
curl -X POST http://localhost:8000/quote \
  -H "Content-Type: application/json" \
  -d '{"ticker": "PETR4"}'
```

**Resposta:**
```json
{
  "symbol": "PETR4",
  "shortName": "PETR4",
  "longName": "Petroleo Brasileiro SA Pfd",
  "regularMarketPrice": 42.87,
  "regularMarketChange": -0.29,
  "regularMarketChangePercent": -0.67,
  "regularMarketDayHigh": 43.1,
  "regularMarketDayLow": 42.5,
  "regularMarketOpen": 43.0,
  "regularMarketPreviousClose": 43.16,
  "regularMarketVolume": 23456789,
  "fiftyTwoWeekHigh": 45.8,
  "fiftyTwoWeekLow": 31.2,
  "currency": "BRL"
}
```

## Modelos de Dados

### QuoteRequest
```python
class QuoteRequest(BaseModel):
    ticker: str
```

### QuoteResponse
```python
class QuoteResponse(BaseModel):
    symbol: str
    shortName: Optional[str] = None
    longName: Optional[str] = None
    regularMarketPrice: Optional[float] = None
    regularMarketChange: Optional[float] = None
    regularMarketChangePercent: Optional[float] = None
    regularMarketDayHigh: Optional[float] = None
    regularMarketDayLow: Optional[float] = None
    regularMarketOpen: Optional[float] = None
    regularMarketPreviousClose: Optional[float] = None
    regularMarketVolume: Optional[int] = None
    fiftyTwoWeekHigh: Optional[float] = None
    fiftyTwoWeekLow: Optional[float] = None
    currency: Optional[str] = None
```

## Configuração do Ambiente

### Variáveis de Ambiente
```bash
# Não necessário - usa Yahoo Finance gratuitamente
```

### Dependências Python
```bash
pip install -r requirements.txt
```

### Dependências Node.js
```bash
npm install
```

## Como Usar

### 1. Iniciar Backend
```bash
cd backend
python main.py
```

### 2. Iniciar Frontend
```bash
cd frontend
npm run dev
```

### 3. Acessar Aplicação
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Estrutura do Projeto

```
Cotacao/
├── backend/
│   ├── main.py              # API FastAPI
│   ├── requirements.txt     # Dependências Python
│   └── .env                # Variáveis de ambiente
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx    # Página principal
│   │   │   └── globals.css # Estilos globais
│   │   ├── components/
│   │   │   ├── QuickQuotes.tsx      # Ticker animado
│   │   │   ├── DetailedQuoteCard.tsx # Card detalhado
│   │   │   ├── LoadingCard.tsx      # Loading
│   │   │   ├── ErrorCard.tsx        # Erro
│   │   │   └── EmptyState.tsx       # Estado vazio
│   │   ├── hooks/
│   │   │   └── useQuoteCards.ts     # Hook React
│   │   ├── lib/
│   │   │   └── api.ts              # Cliente API
│   │   └── types/
│   │       └── quote.ts            # Tipos TypeScript
│   ├── package.json
│   └── tailwind.config.js
└── README.md
```

## Funcionalidades

### Frontend
- ✅ Ticker animado com cotações em tempo real
- ✅ Card detalhado substituível
- ✅ Busca por ticker
- ✅ Quick buttons para ativos populares
- ✅ Design responsivo
- ✅ Tema claro/moderno

### Backend
- ✅ API RESTful
- ✅ Dados em tempo real (Yahoo Finance)
- ✅ Tratamento de erros
- ✅ CORS configurado
- ✅ Documentação automática

## Manipulação da API

### Exemplos de Uso

#### JavaScript/TypeScript
```typescript
// Cliente API
const response = await fetch('http://localhost:8000/quote', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ ticker: 'PETR4' })
});

const data = await response.json();
console.log(data.regularMarketPrice); // 42.87
```

#### Python
```python
import requests

response = requests.post(
  'http://localhost:8000/quote',
  json={'ticker': 'PETR4'}
)

data = response.json()
print(data['regularMarketPrice'])  # 42.87
```

#### cURL
```bash
curl -X POST http://localhost:8000/quote \
  -H "Content-Type: application/json" \
  -d '{"ticker": "PETR4"}' | jq '.regularMarketPrice'
```

## Rate Limits

- **Yahoo Finance**: Limitação implícita pelo serviço
- **Recomendação**: Cache de 30 segundos para dados

## Tratamento de Erros

### Códigos de Status
- `200`: Sucesso
- `404`: Ticker não encontrado
- `500`: Erro interno do servidor
- `429`: Limite de requisições excedido

### Respostas de Erro
```json
{
  "detail": "Ticker não encontrado"
}
```

## Deploy

### Backend (Produção)
```bash
# Docker
docker build -t b3-api .
docker run -p 8000:8000 b3-api

# ou UVicorn
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Frontend (Produção)
```bash
npm run build
npm start
```

## Contribuição

1. Fork o projeto
2. Create feature branch
3. Commit changes
4. Push to branch
5. Pull request

## Licença

MIT License
