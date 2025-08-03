# 🏦 QuantumFinance Credit Score Classification

Sistema completo de MLOps para classificação de score de crédito da QuantumFinance, desenvolvido para parcerias com empresas clientes.

## 📋 Visão Geral

Este projeto implementa uma solução completa de Machine Learning Operations (MLOps) para fornecer scores de crédito para parceiros da QuantumFinance. O sistema inclui:

- **Template de repositório** organizado para MLOps
- **Rastreamento de experimentos** com MLflow
- **Versionamento de modelos** com DVC
- **API segura** com autenticação e throttling
- **Documentação completa** da API
- **Aplicação Streamlit** para demonstração

## 🏗️ Arquitetura do Projeto

```
quantumfinance-credit-score/
│
├── data/                     # Dados brutos e processados
│   ├── raw/                  # Dataset original (credit_score.csv)
│   ├── processed/            # Dados limpos e prontos para treino
│
├── notebooks/                # Notebooks de análise exploratória
│   └── exploratory_analysis.ipynb
│
├── src/
│   ├── data/                 # Scripts de processamento
│   │   └── preprocess.py
│   ├── models/               # Treinamento e avaliação
│   │   ├── train.py
│   │   └── evaluate.py
│   ├── api/                  # Código da API FastAPI
│   │   ├── main.py
│   │   └── auth.py
│   └── utils.py              # Funções auxiliares
│
├── models/                   # Modelos treinados (versionados)
│
├── experiments/              # Logs de experimentos (MLflow)
│
├── api/                      # Configurações da API
│   ├── requirements.txt
│   └── Dockerfile
│
├── streamlit_app/            # Aplicação Streamlit
│   ├── app.py
│   └── requirements.txt
│
├── config/                   # Arquivos de configuração
│   └── settings.yaml
│
├── params.yaml               # Hiperparâmetros do modelo
├── requirements.txt          # Dependências gerais
└── README.md
```

## 🚀 Quick Start

### 1. Pré-requisitos

- Python 3.9+ (recomendado: Python 3.11 ou 3.12)
- Git
- Docker (opcional)

**⚠️ Nota:** Se você estiver usando Python 3.13, consulte o guia específico: [PYTHON_3.13_SETUP.md](PYTHON_3.13_SETUP.md)

### 2. Instalação

```bash
# Clone o repositório
git clone <repository-url>
cd quantumfinance-credit-score

# Crie um ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# Instale as dependências
# Opção 1: Instalação normal
pip install -r requirements.txt

# Opção 2: Para Python 3.13 ou problemas de compatibilidade
./install_minimal.sh
```

### 3. Download do Dataset

Baixe o dataset do Kaggle e coloque em `data/raw/credit_score.csv`:

```bash
# Crie o diretório se não existir
mkdir -p data/raw

# Baixe o dataset (substitua pelo caminho correto)
# Dataset: https://www.kaggle.com/datasets/parisrohan/credit-score-classification
```

### 4. Execução do Pipeline

```bash
# 1. Pré-processamento dos dados
python src/data/preprocess.py

# 2. Treinamento do modelo
python src/models/train.py

# 3. Avaliação do modelo
python src/models/evaluate.py
```

### 5. Execução da API

```bash
# Inicie a API
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### 6. Execução da Aplicação Streamlit

```bash
# Em outro terminal
cd streamlit_app
streamlit run app.py
```

## 🔧 Configuração

### Parâmetros do Modelo

Edite `params.yaml` para ajustar hiperparâmetros:

```yaml
model:
  type: "RandomForestClassifier"
  random_state: 42
  n_estimators: 100
  max_depth: 10
  min_samples_split: 2
  min_samples_leaf: 1
```

### Configurações da API

Edite `config/settings.yaml` para configurações de segurança:

```yaml
security:
  secret_key: "your-secret-key-here-change-in-production"
  algorithm: "HS256"
  access_token_expire_minutes: 30

rate_limit:
  requests_per_minute: 60
  burst_size: 10
```

## 🔐 Autenticação

### Usuários Padrão

- **Admin**: `admin` / `admin123`
- **Partner 1**: `partner1` / `partner123`
- **Partner 2**: `partner2` / `partner456`

### Obtenção de Token

```bash
curl -X POST "http://localhost:8000/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "partner1", "password": "partner123"}'
```

## 📊 API Endpoints

### Autenticação

- `POST /auth/login` - Login e obtenção de token
- `GET /auth/me` - Informações do usuário atual

### Predições

- `POST /predict` - Predição individual
- `POST /predict/batch` - Predição em lote (máx. 100 registros)

### Monitoramento

- `GET /health` - Status da API
- `GET /model/info` - Informações do modelo

### Admin (Apenas Admin)

- `POST /model/reload` - Recarregar modelo
- `GET /admin/users` - Listar usuários

## 📈 Exemplo de Uso da API

### Predição Individual

```python
import requests

# Login
response = requests.post("http://localhost:8000/auth/login", json={
    "username": "partner1",
    "password": "partner123"
})
token = response.json()["access_token"]

# Headers
headers = {"Authorization": f"Bearer {token}"}

# Dados do cliente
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

# Fazer predição
response = requests.post(
    "http://localhost:8000/predict",
    json=customer_data,
    headers=headers
)

result = response.json()
print(f"Credit Score: {result['prediction']}")
print(f"Confidence: {result['confidence']:.2%}")
```

## 🐳 Docker

### Construir Imagem

```bash
docker build -f api/Dockerfile -t quantumfinance-credit-score .
```

### Executar Container

```bash
docker run -p 8000:8000 quantumfinance-credit-score
```

## 📊 MLflow

### Acessar Interface

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Acesse: http://localhost:5000

### Logs de Experimentos

- Experimentos salvos em `mlflow/`
- Modelos registrados no Model Registry
- Métricas e parâmetros rastreados

## 🔍 Monitoramento

### Health Check

```bash
curl http://localhost:8000/health
```

### Métricas do Modelo

```bash
curl -H "Authorization: Bearer <token>" http://localhost:8000/model/info
```

## 📝 Documentação da API

Acesse a documentação interativa:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testes

```bash
# Executar testes
pytest tests/

# Cobertura de código
pytest --cov=src tests/
```

## 📊 Análise Exploratória

Execute o notebook de análise exploratória:

```bash
jupyter notebook notebooks/exploratory_analysis.ipynb
```

## 🔄 CI/CD

### GitHub Actions

O projeto inclui workflows para:

- Testes automáticos
- Build e deploy da API
- Validação de qualidade de código

### DVC Pipeline

```bash
# Executar pipeline DVC
dvc repro

# Push de dados e modelos
dvc push
```

## 🛡️ Segurança

### Rate Limiting

- 60 requisições por minuto por usuário
- Burst de 10 requisições

### Autenticação

- JWT tokens com expiração de 30 minutos
- Senhas hasheadas com bcrypt
- Role-based access control

### Validação

- Validação de entrada com Pydantic
- Sanitização de dados
- Validação de tipos e ranges

## 📈 Performance

### Métricas do Modelo

- **Acurácia**: ~85%
- **F1-Score**: ~0.84
- **ROC AUC**: ~0.92

### Latência da API

- **Predição individual**: < 100ms
- **Predição em lote**: < 2s (100 registros)

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 📞 Suporte

Para suporte técnico ou dúvidas:

- **Email**: tech-support@quantumfinance.com
- **Documentação**: [Link para documentação]
- **Issues**: [GitHub Issues]

## 🔄 Changelog

### v1.0.0 (2024-01-XX)
- ✅ Implementação inicial do sistema
- ✅ API FastAPI com autenticação
- ✅ Aplicação Streamlit
- ✅ Rastreamento com MLflow
- ✅ Documentação completa

---

**Desenvolvido com ❤️ pela equipe QuantumFinance** 