# 🚀 Guia de Execução - QuantumFinance Credit Score

Este guia fornece instruções passo a passo para executar o sistema completo de MLOps da QuantumFinance.

## 📋 Pré-requisitos

- Python 3.9+
- Git
- Docker (opcional)
- Acesso ao Kaggle (para download do dataset)

## 🔧 Instalação e Configuração

### 1. Clone e Setup Inicial

```bash
# Clone o repositório (substitua pela URL correta)
git clone <repository-url>
cd quantumfinance-credit-score

# Opção 1: Setup normal
python setup.py

# Opção 2: Para Python 3.13 ou problemas de compatibilidade
./install.sh
```

### 2. Download do Dataset

```bash
# Opção 1: Download via Kaggle CLI
kaggle datasets download -d parisrohan/credit-score-classification
unzip credit-score-classification.zip
mv credit_score.csv data/raw/

# Opção 2: Download manual
# Acesse: https://www.kaggle.com/datasets/parisrohan/credit-score-classification
# Baixe e coloque o arquivo credit_score.csv em data/raw/
```

### 3. Verificação da Instalação

```bash
# Teste completo da instalação
python test_setup.py

# Verifique se todas as dependências foram instaladas
pip list | grep -E "(fastapi|streamlit|mlflow|scikit-learn)"

# Verifique se o dataset está no lugar correto
ls -la data/raw/credit_score.csv
```

## 🔄 Execução do Pipeline MLOps

### Passo 1: Pré-processamento dos Dados

```bash
# Execute o script de pré-processamento
python src/data/preprocess.py

# Verifique os arquivos gerados
ls -la data/processed/
```

**Arquivos esperados:**
- `X_train.csv` - Features de treino
- `X_test.csv` - Features de teste
- `y_train.csv` - Target de treino
- `y_test.csv` - Target de teste
- `preprocessing_info.json` - Informações do pré-processamento

### Passo 2: Treinamento do Modelo

```bash
# Execute o treinamento
python src/models/train.py

# Verifique os arquivos gerados
ls -la models/
```

**Arquivos esperados:**
- `model_v1_YYYYMMDD_HHMMSS.joblib` - Modelo treinado
- `model_v1_YYYYMMDD_HHMMSS_preprocessing.json` - Info de pré-processamento
- `model_v1_YYYYMMDD_HHMMSS_metadata.json` - Metadados do modelo
- `model_v1_YYYYMMDD_HHMMSS_evaluation.json` - Resultados da avaliação

### Passo 3: Avaliação do Modelo

```bash
# Execute a avaliação
python src/models/evaluate.py

# Verifique os arquivos gerados
ls -la experiments/
```

**Arquivos esperados:**
- `evaluation_results_YYYYMMDD_HHMMSS.json` - Métricas detalhadas
- `evaluation_report_YYYYMMDD_HHMMSS.html` - Relatório HTML
- `confusion_matrix_YYYYMMDD_HHMMSS.png` - Matriz de confusão
- `roc_curves_YYYYMMDD_HHMMSS.png` - Curvas ROC
- `feature_importance_YYYYMMDD_HHMMSS.png` - Importância das features

## 🌐 Execução da API

### Passo 1: Iniciar a API

```bash
# Inicie a API FastAPI
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Passo 2: Verificar Status da API

```bash
# Teste o health check
curl http://localhost:8000/health

# Acesse a documentação
# Swagger UI: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc
```

### Passo 3: Testar Autenticação

```bash
# Teste o login
curl -X POST "http://localhost:8000/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "partner1", "password": "partner123"}'
```

### Passo 4: Fazer uma Predição

```bash
# Use o token obtido no passo anterior
TOKEN="seu_token_aqui"

curl -X POST "http://localhost:8000/predict" \
     -H "Authorization: Bearer $TOKEN" \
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

## 📊 Execução da Aplicação Streamlit

### Passo 1: Iniciar Streamlit

```bash
# Em outro terminal
cd streamlit_app
streamlit run app.py
```

### Passo 2: Acessar a Interface

- Abra o navegador em: http://localhost:8501
- Faça login com as credenciais:
  - Username: `partner1`
  - Password: `partner123`

### Passo 3: Testar Funcionalidades

1. **Predição Individual:**
   - Preencha o formulário com dados de um cliente
   - Clique em "Predict Credit Score"
   - Visualize o resultado

2. **Predição em Lote:**
   - Faça upload de um arquivo CSV
   - Execute predições em lote
   - Baixe os resultados

3. **Histórico:**
   - Visualize predições anteriores
   - Analise estatísticas

## 📈 MLflow e Monitoramento

### Passo 1: Acessar MLflow

```bash
# Inicie a interface do MLflow
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

### Passo 2: Explorar Experimentos

- Acesse: http://localhost:5000
- Visualize experimentos e métricas
- Compare diferentes execuções

## 🐳 Execução com Docker

### Passo 1: Construir Imagem

```bash
# Construa a imagem Docker
docker build -f api/Dockerfile -t quantumfinance-credit-score .
```

### Passo 2: Executar Container

```bash
# Execute o container
docker run -p 8000:8000 quantumfinance-credit-score
```

## 🔍 Troubleshooting

### Problemas Comuns

1. **Erro: "No module named 'fastapi'"**
   ```bash
   pip install -r requirements.txt
   pip install -r api/requirements.txt
   ```

2. **Erro: "Cython.Compiler.Errors.CompileError" (Python 3.13)**
   ```bash
   # Use o script de instalação especializado
   ./install.sh
   
   # Ou instale manualmente na ordem correta
   pip install --upgrade pip wheel setuptools
   pip install numpy==1.26.2 scipy==1.11.4
   pip install scikit-learn==1.4.0
   pip install -r requirements.txt
   ```

2. **Erro: "Dataset not found"**
   ```bash
   # Verifique se o arquivo existe
   ls -la data/raw/credit_score.csv
   
   # Se não existir, baixe novamente
   # Veja seção "Download do Dataset"
   ```

3. **Erro: "Model not loaded"**
   ```bash
   # Execute o pipeline completo
   python src/data/preprocess.py
   python src/models/train.py
   ```

4. **Erro: "Port already in use"**
   ```bash
   # Mude a porta
   uvicorn src.api.main:app --host 0.0.0.0 --port 8001
   
   # Ou mate o processo
   lsof -ti:8000 | xargs kill -9
   ```

5. **Erro: "Authentication failed"**
   ```bash
   # Verifique as credenciais
   # Usuários padrão:
   # admin/admin123
   # partner1/partner123
   # partner2/partner456
   ```

### Logs e Debug

```bash
# Verifique logs da API
tail -f logs/app.log

# Verifique logs do MLflow
tail -f mlflow.log

# Debug mode
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug
```

## 📊 Verificação de Performance

### Teste de Carga

```bash
# Instale o Apache Bench
# Ubuntu/Debian: sudo apt-get install apache2-utils
# macOS: brew install httpd

# Teste de carga básico
ab -n 100 -c 10 -H "Authorization: Bearer $TOKEN" \
   -p test_data.json -T application/json \
   http://localhost:8000/predict
```

### Monitoramento de Métricas

```bash
# Verifique métricas do modelo
curl -H "Authorization: Bearer $TOKEN" \
     http://localhost:8000/model/info

# Verifique status da API
curl http://localhost:8000/health
```

## 🔄 Pipeline DVC (Opcional)

```bash
# Execute pipeline completo
dvc repro

# Push de dados e modelos
dvc push

# Pull de dados e modelos
dvc pull
```

## 📝 Checklist de Execução

- [ ] Dataset baixado em `data/raw/credit_score.csv`
- [ ] Pré-processamento executado com sucesso
- [ ] Modelo treinado e salvo
- [ ] Avaliação executada
- [ ] API iniciada e respondendo
- [ ] Streamlit iniciado e acessível
- [ ] MLflow acessível
- [ ] Testes de predição funcionando
- [ ] Logs sendo gerados corretamente

## 🆘 Suporte

Se encontrar problemas:

1. Verifique os logs em `logs/`
2. Consulte a documentação em `README.md`
3. Verifique a documentação da API em `API_DOCUMENTATION.md`
4. Abra uma issue no repositório

---

**Boa sorte com a execução! 🚀** 