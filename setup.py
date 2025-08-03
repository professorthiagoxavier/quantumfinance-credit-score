#!/usr/bin/env python3
"""
Setup script for QuantumFinance Credit Score Classification project.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def create_directories():
    """Create necessary directories."""
    directories = [
        "data/raw",
        "data/processed", 
        "models",
        "experiments",
        "mlflow",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"📁 Created directory: {directory}")

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 9):
        print("❌ Python 3.9 or higher is required")
        sys.exit(1)
    print(f"✅ Python version: {sys.version}")

def install_dependencies():
    """Install project dependencies."""
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        return False
    
    # Install API dependencies
    if not run_command("pip install -r api/requirements.txt", "Installing API dependencies"):
        return False
    
    # Install Streamlit dependencies
    if not run_command("pip install -r streamlit_app/requirements.txt", "Installing Streamlit dependencies"):
        return False
    
    return True

def setup_git():
    """Setup Git repository."""
    if not os.path.exists(".git"):
        if not run_command("git init", "Initializing Git repository"):
            return False
        
        if not run_command("git add .", "Adding files to Git"):
            return False
        
        if not run_command('git commit -m "Initial commit: QuantumFinance Credit Score project"', "Making initial commit"):
            return False
    
    return True

def setup_dvc():
    """Setup DVC for data versioning."""
    if not run_command("dvc init", "Initializing DVC"):
        return False
    
    # Add data directories to DVC
    if not run_command("dvc add data/raw", "Adding raw data to DVC"):
        return False
    
    if not run_command("dvc add data/processed", "Adding processed data to DVC"):
        return False
    
    if not run_command("dvc add models", "Adding models to DVC"):
        return False
    
    return True

def create_env_file():
    """Create environment file template."""
    env_content = """# Environment variables for QuantumFinance Credit Score API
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
"""
    
    with open(".env.template", "w") as f:
        f.write(env_content)
    
    print("📄 Created .env.template file")

def download_sample_data():
    """Download sample data if not present."""
    data_file = "data/raw/credit_score.csv"
    
    if not os.path.exists(data_file):
        print("📥 Sample data not found. Please download the dataset manually:")
        print("   Dataset URL: https://www.kaggle.com/datasets/parisrohan/credit-score-classification")
        print(f"   Save as: {data_file}")
        print("\n   Or run: kaggle datasets download -d parisrohan/credit-score-classification")
        print("   Then extract and move credit_score.csv to data/raw/")
    else:
        print("✅ Sample data found")

def main():
    """Main setup function."""
    print("🚀 Setting up QuantumFinance Credit Score Classification project")
    print("=" * 60)
    
    # Check Python version
    check_python_version()
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Setup Git
    if not setup_git():
        print("⚠️ Git setup failed, continuing...")
    
    # Setup DVC
    if not setup_dvc():
        print("⚠️ DVC setup failed, continuing...")
    
    # Create environment file
    create_env_file()
    
    # Check for sample data
    download_sample_data()
    
    print("\n" + "=" * 60)
    print("✅ Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Download the dataset to data/raw/credit_score.csv")
    print("2. Run: python src/data/preprocess.py")
    print("3. Run: python src/models/train.py")
    print("4. Run: python src/models/evaluate.py")
    print("5. Start API: uvicorn src.api.main:app --host 0.0.0.0 --port 8000")
    print("6. Start Streamlit: cd streamlit_app && streamlit run app.py")
    print("\n📚 Documentation: README.md")
    print("🔗 API Docs: http://localhost:8000/docs")

if __name__ == "__main__":
    main() 