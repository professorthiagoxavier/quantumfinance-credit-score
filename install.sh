#!/bin/bash

# QuantumFinance Credit Score - Installation Script
# This script handles compatibility issues and installs all dependencies

set -e  # Exit on any error

echo "🚀 QuantumFinance Credit Score - Installation Script"
echo "=================================================="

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

# Install numpy and scipy first (required for scikit-learn)
echo "📦 Installing numpy and scipy..."
pip install numpy==1.26.2

# Try to install scipy with pre-compiled wheels first
echo "📦 Installing scipy (trying pre-compiled wheels)..."
if ! pip install scipy==1.11.4; then
    echo "⚠️ Failed to install scipy with pre-compiled wheels, trying alternative..."
    # Try alternative scipy version or install without scipy for now
    pip install scipy==1.12.0 || echo "⚠️ Scipy installation failed, continuing without it..."
fi

# Install scikit-learn with specific version for Python 3.13 compatibility
echo "🤖 Installing scikit-learn..."
if [[ "$PYTHON_VERSION" == "3.13" ]]; then
    echo "📋 Python 3.13 detected - using compatible scikit-learn version"
    # Try latest version first, then fallback
    pip install scikit-learn==1.4.0 || pip install scikit-learn==1.3.2
else
    pip install scikit-learn==1.4.0
fi

# Install other ML dependencies
echo "📦 Installing ML dependencies..."
pip install pandas==2.1.4 matplotlib==3.8.2 seaborn==0.13.0

# Install MLOps dependencies
echo "🔬 Installing MLOps dependencies..."
pip install mlflow==2.8.1 dvc==3.30.1

# Install API dependencies
echo "🌐 Installing API dependencies..."
pip install fastapi==0.104.1 "uvicorn[standard]==0.24.0" python-multipart==0.0.6
pip install "python-jose[cryptography]==3.3.0" "passlib[bcrypt]==1.7.4" pydantic==2.5.0

# Install Streamlit dependencies
echo "🎨 Installing Streamlit dependencies..."
pip install streamlit==1.29.0 requests==2.31.0 plotly==5.17.0
pip install streamlit-option-menu==0.3.6 streamlit-aggrid==0.3.4 streamlit-authenticator==0.2.3

# Install other dependencies
echo "📦 Installing other dependencies..."
pip install pyyaml==6.0.1 python-dotenv==1.0.0 joblib==1.3.2 structlog==23.2.0

# Install development dependencies
echo "🛠️ Installing development dependencies..."
pip install pytest==7.4.3 pytest-asyncio==0.21.1 black==23.11.0 flake8==6.1.0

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
echo "✅ Installation completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Download the dataset:"
echo "   kaggle datasets download -d parisrohan/credit-score-classification"
echo "   mv credit_score.csv data/raw/"
echo ""
echo "2. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "3. Run the pipeline:"
echo "   python src/data/preprocess.py"
echo "   python src/models/train.py"
echo "   python src/models/evaluate.py"
echo ""
echo "4. Start the API:"
echo "   uvicorn src.api.main:app --host 0.0.0.0 --port 8000"
echo ""
echo "5. Start Streamlit:"
echo "   cd streamlit_app && streamlit run app.py"
echo ""
echo "📚 Documentation: README.md"
echo "🔗 API Docs: http://localhost:8000/docs" 