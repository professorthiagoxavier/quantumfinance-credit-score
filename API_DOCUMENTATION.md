# 📚 API Documentation - QuantumFinance Credit Score

## Visão Geral

A API de Credit Score da QuantumFinance fornece endpoints seguros para predição de scores de crédito usando modelos de machine learning. A API é construída com FastAPI e inclui autenticação JWT, rate limiting e validação de dados.

## 🔐 Autenticação

### Login

**Endpoint:** `POST /auth/login`

**Descrição:** Autentica um usuário e retorna um token JWT.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Exemplo:**
```bash
curl -X POST "http://localhost:8000/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "partner1", "password": "partner123"}'
```

### Verificar Usuário Atual

**Endpoint:** `GET /auth/me`

**Descrição:** Retorna informações do usuário autenticado.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "username": "partner1",
  "role": "partner"
}
```

## 🎯 Predições

### Predição Individual

**Endpoint:** `POST /predict`

**Descrição:** Faz uma predição de score de crédito para um cliente individual.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "Age": 30,
  "Annual_Income": 50000.0,
  "Monthly_Inhand_Salary": 4000.0,
  "Num_Bank_Accounts": 2,
  "Num_Credit_Card": 2,
  "Interest_Rate": 15.0,
  "Num_of_Loan": 1,
  "Delay_from_due_date": 0,
  "Num_of_Delayed_Payment": 0,
  "Changed_Credit_Limit": 0.0,
  "Num_Credit_Inquiries": 0,
  "Outstanding_Debt": 0.0,
  "Credit_Utilization_Ratio": 30.0,
  "Total_EMI_per_month": 0.0,
  "Amount_invested_monthly": 0.0,
  "Monthly_Balance": 0.0,
  "Occupation": "Engineer",
  "Credit_Mix": "Good",
  "Payment_of_Min_Amount": "Yes",
  "Payment_Behaviour": "Low_spent_Small_value_payments",
  "Credit_History_Age": "3 years"
}
```

**Response:**
```json
{
  "prediction": "Good",
  "probability": {
    "Poor": 0.05,
    "Standard": 0.15,
    "Good": 0.80
  },
  "confidence": 0.80,
  "model_version": "model_v1_20240101_120000",
  "timestamp": "2024-01-01T12:00:00"
}
```

**Exemplo:**
```bash
curl -X POST "http://localhost:8000/predict" \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{
       "Age": 30,
       "Annual_Income": 50000.0,
       "Monthly_Inhand_Salary": 4000.0,
       "Num_Bank_Accounts": 2,
       "Num_Credit_Card": 2,
       "Interest_Rate": 15.0,
       "Num_of_Loan": 1,
       "Delay_from_due_date": 0,
       "Num_of_Delayed_Payment": 0,
       "Changed_Credit_Limit": 0.0,
       "Num_Credit_Inquiries": 0,
       "Outstanding_Debt": 0.0,
       "Credit_Utilization_Ratio": 30.0,
       "Total_EMI_per_month": 0.0,
       "Amount_invested_monthly": 0.0,
       "Monthly_Balance": 0.0,
       "Occupation": "Engineer",
       "Credit_Mix": "Good",
       "Payment_of_Min_Amount": "Yes",
       "Payment_Behaviour": "Low_spent_Small_value_payments",
       "Credit_History_Age": "3 years"
     }'
```

### Predição em Lote

**Endpoint:** `POST /predict/batch`

**Descrição:** Faz predições para múltiplos clientes (máximo 100 registros).

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
[
  {
    "Age": 30,
    "Annual_Income": 50000.0,
    // ... outros campos
  },
  {
    "Age": 35,
    "Annual_Income": 60000.0,
    // ... outros campos
  }
]
```

**Response:**
```json
{
  "predictions": [
    {
      "prediction": "Good",
      "probability": {"Poor": 0.05, "Standard": 0.15, "Good": 0.80},
      "confidence": 0.80,
      "model_version": "model_v1_20240101_120000",
      "timestamp": "2024-01-01T12:00:00"
    }
  ],
  "total_processed": 2,
  "successful_predictions": 2,
  "timestamp": "2024-01-01T12:00:00"
}
```

## 📊 Monitoramento

### Health Check

**Endpoint:** `GET /health`

**Descrição:** Verifica o status da API e do modelo.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_version": "model_v1_20240101_120000",
  "timestamp": "2024-01-01T12:00:00"
}
```

### Informações do Modelo

**Endpoint:** `GET /model/info`

**Descrição:** Retorna informações detalhadas sobre o modelo atual.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "model_version": "model_v1_20240101_120000",
  "model_type": "RandomForestClassifier",
  "training_timestamp": "2024-01-01T10:00:00",
  "feature_names": ["Age", "Annual_Income", ...],
  "target_classes": ["Poor", "Standard", "Good"],
  "performance_metrics": {
    "accuracy": 0.85,
    "f1_score": 0.84,
    "roc_auc": 0.92
  }
}
```

## 👨‍💼 Endpoints Administrativos

### Recarregar Modelo

**Endpoint:** `POST /model/reload`

**Descrição:** Recarrega o modelo mais recente (apenas admin).

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "message": "Model reloaded successfully",
  "model_version": "model_v1_20240101_120000",
  "timestamp": "2024-01-01T12:00:00"
}
```

### Listar Usuários

**Endpoint:** `GET /admin/users`

**Descrição:** Lista todos os usuários (apenas admin).

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "users": [
    {"username": "admin", "role": "admin"},
    {"username": "partner1", "role": "partner"},
    {"username": "partner2", "role": "partner"}
  ]
}
```

## 📋 Esquemas de Dados

### CreditScoreRequest

```json
{
  "Age": "integer (18-100)",
  "Annual_Income": "float (>= 0)",
  "Monthly_Inhand_Salary": "float (>= 0)",
  "Num_Bank_Accounts": "integer (>= 0)",
  "Num_Credit_Card": "integer (>= 0)",
  "Interest_Rate": "float (0-100)",
  "Num_of_Loan": "integer (>= 0)",
  "Delay_from_due_date": "integer (>= 0)",
  "Num_of_Delayed_Payment": "integer (>= 0)",
  "Changed_Credit_Limit": "float",
  "Num_Credit_Inquiries": "integer (>= 0)",
  "Outstanding_Debt": "float (>= 0)",
  "Credit_Utilization_Ratio": "float (0-100)",
  "Total_EMI_per_month": "float (>= 0)",
  "Amount_invested_monthly": "float (>= 0)",
  "Monthly_Balance": "float",
  "Occupation": "string",
  "Credit_Mix": "string (Good/Standard/Bad)",
  "Payment_of_Min_Amount": "string (Yes/No)",
  "Payment_Behaviour": "string",
  "Credit_History_Age": "string"
}
```

### CreditScoreResponse

```json
{
  "prediction": "string (Poor/Standard/Good)",
  "probability": {
    "Poor": "float (0-1)",
    "Standard": "float (0-1)",
    "Good": "float (0-1)"
  },
  "confidence": "float (0-1)",
  "model_version": "string",
  "timestamp": "string (ISO 8601)"
}
```

## 🚨 Códigos de Erro

### 400 Bad Request
- Dados de entrada inválidos
- Campos obrigatórios ausentes
- Valores fora dos ranges permitidos

### 401 Unauthorized
- Token JWT ausente ou inválido
- Token expirado

### 403 Forbidden
- Usuário sem permissão para o endpoint
- Role insuficiente

### 429 Too Many Requests
- Rate limit excedido
- Muitas requisições em um curto período

### 500 Internal Server Error
- Erro interno do servidor
- Modelo não carregado

### 503 Service Unavailable
- API indisponível
- Modelo em manutenção

## 🔒 Segurança

### Rate Limiting
- **Limite:** 60 requisições por minuto por usuário
- **Burst:** 10 requisições simultâneas
- **Headers de resposta:**
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Reset`

### Autenticação
- **Tipo:** JWT (JSON Web Token)
- **Algoritmo:** HS256
- **Expiração:** 30 minutos
- **Refresh:** Não implementado (fazer novo login)

### Validação
- **Entrada:** Validação com Pydantic
- **Sanitização:** Remoção de caracteres perigosos
- **Ranges:** Validação de valores mínimos/máximos

## 📈 Exemplos de Uso

### Python

```python
import requests
import json

# Login
response = requests.post("http://localhost:8000/auth/login", json={
    "username": "partner1",
    "password": "partner123"
})
token = response.json()["access_token"]

# Headers para requisições autenticadas
headers = {"Authorization": f"Bearer {token}"}

# Predição individual
customer_data = {
    "Age": 30,
    "Annual_Income": 50000.0,
    "Monthly_Inhand_Salary": 4000.0,
    "Num_Bank_Accounts": 2,
    "Num_Credit_Card": 2,
    "Interest_Rate": 15.0,
    "Num_of_Loan": 1,
    "Delay_from_due_date": 0,
    "Num_of_Delayed_Payment": 0,
    "Changed_Credit_Limit": 0.0,
    "Num_Credit_Inquiries": 0,
    "Outstanding_Debt": 0.0,
    "Credit_Utilization_Ratio": 30.0,
    "Total_EMI_per_month": 0.0,
    "Amount_invested_monthly": 0.0,
    "Monthly_Balance": 0.0,
    "Occupation": "Engineer",
    "Credit_Mix": "Good",
    "Payment_of_Min_Amount": "Yes",
    "Payment_Behaviour": "Low_spent_Small_value_payments",
    "Credit_History_Age": "3 years"
}

response = requests.post(
    "http://localhost:8000/predict",
    json=customer_data,
    headers=headers
)

result = response.json()
print(f"Credit Score: {result['prediction']}")
print(f"Confidence: {result['confidence']:.2%}")
```

### JavaScript

```javascript
// Login
const loginResponse = await fetch('http://localhost:8000/auth/login', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        username: 'partner1',
        password: 'partner123'
    })
});

const { access_token } = await loginResponse.json();

// Predição
const customerData = {
    Age: 30,
    Annual_Income: 50000.0,
    // ... outros campos
};

const predictionResponse = await fetch('http://localhost:8000/predict', {
    method: 'POST',
    headers: {
        'Authorization': `Bearer ${access_token}`,
        'Content-Type': 'application/json'
    },
    body: JSON.stringify(customerData)
});

const result = await predictionResponse.json();
console.log(`Credit Score: ${result.prediction}`);
console.log(`Confidence: ${(result.confidence * 100).toFixed(1)}%`);
```

## 🔗 Links Úteis

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health
- **GitHub Repository:** [Link do repositório]

## 📞 Suporte

Para suporte técnico ou dúvidas sobre a API:

- **Email:** api-support@quantumfinance.com
- **Documentação:** [Link da documentação]
- **Issues:** [GitHub Issues]

---

**Versão da API:** 1.0.0  
**Última atualização:** Janeiro 2024 