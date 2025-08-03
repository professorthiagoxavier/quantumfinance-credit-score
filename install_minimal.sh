#!/bin/bash

# QuantumFinance Credit Score - Minimal Installation Script
# This script uses the latest versions compatible with Python 3.13

set -e  # Exit on any error

echo "🚀 QuantumFinance Credit Score - Minimal Installation Script"
echo "=========================================================="

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
echo "📋 Python version: $PYTHON_VERSION"

# Extract major and minor version numbers for comparison
MAJOR_VERSION=$(echo $PYTHON_VERSION | cut -d. -f1)
MINOR_VERSION=$(echo $PYTHON_VERSION | cut -d. -f2)

# Check if Python version is compatible (3.9 or higher)
if [[ $MAJOR_VERSION -lt 3 ]] || [[ $MAJOR_VERSION -eq 3 && $MINOR_VERSION -lt 9 ]]; then
    echo "❌ Python 3.9 or higher is required. Current version: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python version $PYTHON_VERSION is compatible"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install wheel and setuptools first
echo "🔧 Installing build dependencies..."
pip install wheel setuptools

# Install latest compatible versions
echo "📦 Installing latest compatible versions..."

# Core ML libraries (latest versions)
pip install numpy
pip install pandas
pip install scikit-learn
pip install matplotlib
pip install seaborn
pip install joblib

# MLOps
pip install mlflow
pip install dvc

# API
pip install fastapi
pip install "uvicorn[standard]"
pip install python-multipart
pip install "python-jose[cryptography]"
pip install "passlib[bcrypt]"
pip install pydantic

# Streamlit
pip install streamlit
pip install requests
pip install plotly
pip install streamlit-option-menu
pip install streamlit-aggrid
pip install streamlit-authenticator

# Other dependencies
pip install pyyaml
pip install python-dotenv
pip install structlog

# Development
pip install pytest
pip install pytest-asyncio
pip install black
pip install flake8

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data/raw data/processed models experiments mlflow logs

# Create .gitkeep files
touch data/raw/.gitkeep data/processed/.gitkeep models/.gitkeep experiments/.gitkeep

# Create environment file template
echo "📄 Creating environment file template..."
cat > .env.template << 'EOF'
# Environment variables for QuantumFinance Credit Score API
# Copy this file to .env and update the values

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=false

# Security
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Rate Limiting
RATE_LIMIT_REQUESTS_PER_MINUTE=60
RATE_LIMIT_BURST_SIZE=10

# MLflow Configuration
MLFLOW_TRACKING_URI=sqlite:///mlflow.db
MLFLOW_EXPERIMENT_NAME=credit_score_classification

# Database (for production)
DATABASE_URL=sqlite:///./app.db

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
EOF

echo ""
echo "✅ Minimal installation completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Download the dataset:"
echo "   kaggle datasets download -d parisrohan/credit-score-classification"
echo "   mv credit_score.csv data/raw/"
echo ""
echo "2. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "3. Test the setup:"
echo "   python test_setup.py"
echo ""
echo "4. Run the pipeline:"
echo "   python src/data/preprocess.py"
echo "   python src/models/train.py"
echo "   python src/models/evaluate.py"
echo ""
echo "5. Start the API:"
echo "   uvicorn src.api.main:app --host 0.0.0.0 --port 8000"
echo ""
echo "6. Start Streamlit:"
echo "   cd streamlit_app && streamlit run app.py"
echo ""
echo "📚 Documentation: README.md"
echo "🔗 API Docs: http://localhost:8000/docs"
echo ""
echo "ℹ️ Note: This installation uses the latest compatible versions."
echo "   Some features may work differently than with specific versions." 