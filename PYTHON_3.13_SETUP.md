# 🐍 Python 3.13 Setup Guide - QuantumFinance Credit Score

## ⚠️ Problema de Compatibilidade

O Python 3.13 é uma versão muito recente e algumas bibliotecas ainda não são totalmente compatíveis. Este guia resolve os problemas específicos encontrados.

## 🔧 Solução Recomendada

### Opção 1: Usar Python 3.11 ou 3.12 (Recomendado)

```bash
# Instalar Python 3.11 via Homebrew (macOS)
brew install python@3.11

# Ou Python 3.12
brew install python@3.12

# Criar ambiente virtual com versão específica
python3.11 -m venv venv
# ou
python3.12 -m venv venv
```

### Opção 2: Usar Python 3.13 com Dependências Atualizadas

Se você precisa usar Python 3.13, use o script de instalação especializado:

```bash
# Execute o script de instalação
./install.sh
```

## 🚀 Instalação com Python 3.13

### Passo 1: Preparar o Ambiente

```bash
# Navegar para o diretório do projeto
cd quantumfinance-credit-score

# Executar script de instalação
./install.sh
```

### Passo 2: Verificar Instalação

```bash
# Ativar ambiente virtual
source venv/bin/activate

# Verificar versões instaladas
python --version
pip list | grep -E "(scikit-learn|pandas|numpy)"
```

### Passo 3: Testar Importações

```python
# Testar importações críticas
python -c "
import numpy as np
import pandas as pd
import sklearn
import fastapi
import streamlit
print('✅ All imports successful!')
"
```

## 🔍 Troubleshooting Específico para Python 3.13

### Erro: "Cython.Compiler.Errors.CompileError"

**Solução:**
```bash
# Remover ambiente virtual existente
rm -rf venv

# Reinstalar com versões específicas
python3 -m venv venv
source venv/bin/activate

# Instalar dependências na ordem correta
pip install --upgrade pip wheel setuptools
pip install numpy==1.26.2 scipy==1.11.4
pip install scikit-learn==1.4.0
pip install -r requirements.txt
```

### Erro: "metadata-generation-failed"

**Solução:**
```bash
# Instalar compiladores necessários
# macOS:
xcode-select --install

# Ubuntu/Debian:
sudo apt-get install build-essential

# Windows:
# Instalar Visual Studio Build Tools
```

### Erro: "ImportError: cannot import name"

**Solução:**
```bash
# Limpar cache do pip
pip cache purge

# Reinstalar com --no-cache-dir
pip install --no-cache-dir -r requirements.txt
```

## 📦 Dependências Específicas para Python 3.13

### Versões Testadas e Compatíveis

```txt
# Core ML
scikit-learn==1.4.0
pandas==2.1.4
numpy==1.26.2
matplotlib==3.8.2
seaborn==0.13.0

# API
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0

# Streamlit
streamlit==1.29.0
plotly==5.17.0

# MLOps
mlflow==2.8.1
dvc==3.30.1
```

## 🐳 Docker Alternative

Se continuar tendo problemas, use Docker:

```bash
# Construir imagem Docker
docker build -f api/Dockerfile -t quantumfinance-credit-score .

# Executar container
docker run -p 8000:8000 quantumfinance-credit-score
```

## 🔄 Workaround para Desenvolvimento

### Usar Conda (Alternativa)

```bash
# Criar ambiente conda
conda create -n quantumfinance python=3.11
conda activate quantumfinance

# Instalar dependências
conda install scikit-learn pandas numpy matplotlib seaborn
pip install fastapi uvicorn streamlit mlflow dvc
```

### Usar Pyenv (Alternativa)

```bash
# Instalar Python 3.11
pyenv install 3.11.7
pyenv local 3.11.7

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

## 📊 Verificação de Compatibilidade

### Script de Verificação

```bash
#!/bin/bash
echo "🔍 Checking Python 3.13 compatibility..."

python -c "
import sys
print(f'Python version: {sys.version}')

try:
    import numpy as np
    print(f'NumPy version: {np.__version__}')
except ImportError as e:
    print(f'❌ NumPy error: {e}')

try:
    import pandas as pd
    print(f'Pandas version: {pd.__version__}')
except ImportError as e:
    print(f'❌ Pandas error: {e}')

try:
    import sklearn
    print(f'Scikit-learn version: {sklearn.__version__}')
except ImportError as e:
    print(f'❌ Scikit-learn error: {e}')

try:
    import fastapi
    print(f'FastAPI version: {fastapi.__version__}')
except ImportError as e:
    print(f'❌ FastAPI error: {e}')

try:
    import streamlit
    print(f'Streamlit version: {streamlit.__version__}')
except ImportError as e:
    print(f'❌ Streamlit error: {e}')

print('✅ Compatibility check completed!')
"
```

## 🎯 Recomendações Finais

1. **Para Produção:** Use Python 3.11 ou 3.12
2. **Para Desenvolvimento:** Python 3.13 pode funcionar com as versões atualizadas
3. **Para Testes:** Use Docker para garantir consistência
4. **Para CI/CD:** Especifique versões exatas das dependências

## 📞 Suporte

Se ainda encontrar problemas:

1. Verifique se todas as dependências do sistema estão instaladas
2. Use o script `install.sh` fornecido
3. Considere usar uma versão mais estável do Python (3.11/3.12)
4. Abra uma issue no repositório com detalhes do erro

---

**Lembre-se:** Python 3.13 é muito recente e algumas bibliotecas ainda estão sendo atualizadas para compatibilidade total. 