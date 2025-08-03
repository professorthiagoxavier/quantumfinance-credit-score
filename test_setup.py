#!/usr/bin/env python3
"""
Test script to verify QuantumFinance Credit Score setup.
"""

import sys
import importlib
from pathlib import Path

def test_import(module_name, package_name=None):
    """Test if a module can be imported."""
    try:
        if package_name:
            module = importlib.import_module(module_name)
            version = getattr(module, '__version__', 'unknown')
            print(f"✅ {package_name}: {version}")
            return True
        else:
            importlib.import_module(module_name)
            print(f"✅ {module_name}: imported successfully")
            return True
    except ImportError as e:
        print(f"❌ {module_name}: {e}")
        return False
    except Exception as e:
        print(f"⚠️ {module_name}: {e}")
        return False

def test_file_structure():
    """Test if the project structure is correct."""
    required_dirs = [
        "data/raw",
        "data/processed",
        "models",
        "experiments",
        "src/data",
        "src/models",
        "src/api",
        "api",
        "streamlit_app",
        "config"
    ]
    
    required_files = [
        "requirements.txt",
        "params.yaml",
        "config/settings.yaml",
        "src/data/preprocess.py",
        "src/models/train.py",
        "src/models/evaluate.py",
        "src/api/main.py",
        "src/api/auth.py",
        "streamlit_app/app.py"
    ]
    
    print("\n📁 Testing project structure...")
    
    # Test directories
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"✅ Directory: {dir_path}")
        else:
            print(f"❌ Missing directory: {dir_path}")
    
    # Test files
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ File: {file_path}")
        else:
            print(f"❌ Missing file: {file_path}")

def test_ml_imports():
    """Test ML-related imports."""
    print("\n🤖 Testing ML libraries...")
    
    ml_modules = [
        ("numpy", "NumPy"),
        ("pandas", "Pandas"),
        ("sklearn", "Scikit-learn"),
        ("matplotlib", "Matplotlib"),
        ("seaborn", "Seaborn"),
        ("joblib", "Joblib")
    ]
    
    success_count = 0
    for module, name in ml_modules:
        if test_import(module, name):
            success_count += 1
    
    return success_count == len(ml_modules)

def test_api_imports():
    """Test API-related imports."""
    print("\n🌐 Testing API libraries...")
    
    api_modules = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("pydantic", "Pydantic"),
        ("jose", "PyJWT"),
        ("passlib", "Passlib")
    ]
    
    success_count = 0
    for module, name in api_modules:
        if test_import(module, name):
            success_count += 1
    
    return success_count == len(api_modules)

def test_streamlit_imports():
    """Test Streamlit-related imports."""
    print("\n🎨 Testing Streamlit libraries...")
    
    streamlit_modules = [
        ("streamlit", "Streamlit"),
        ("plotly", "Plotly"),
        ("requests", "Requests")
    ]
    
    success_count = 0
    for module, name in streamlit_modules:
        if test_import(module, name):
            success_count += 1
    
    return success_count == len(streamlit_modules)

def test_mlops_imports():
    """Test MLOps-related imports."""
    print("\n🔬 Testing MLOps libraries...")
    
    mlops_modules = [
        ("mlflow", "MLflow"),
        ("dvc", "DVC"),
        ("yaml", "PyYAML")
    ]
    
    success_count = 0
    for module, name in mlops_modules:
        if test_import(module, name):
            success_count += 1
    
    return success_count == len(mlops_modules)

def test_config_files():
    """Test if configuration files can be loaded."""
    print("\n⚙️ Testing configuration files...")
    
    try:
        import yaml
        
        # Test params.yaml
        with open("params.yaml", "r") as f:
            params = yaml.safe_load(f)
        print("✅ params.yaml: loaded successfully")
        
        # Test settings.yaml
        with open("config/settings.yaml", "r") as f:
            settings = yaml.safe_load(f)
        print("✅ config/settings.yaml: loaded successfully")
        
        return True
    except Exception as e:
        print(f"❌ Configuration files: {e}")
        return False

def main():
    """Main test function."""
    print("🧪 QuantumFinance Credit Score - Setup Test")
    print("=" * 50)
    
    # Test Python version
    print(f"🐍 Python version: {sys.version}")
    
    # Test project structure
    test_file_structure()
    
    # Test imports
    ml_ok = test_ml_imports()
    api_ok = test_api_imports()
    streamlit_ok = test_streamlit_imports()
    mlops_ok = test_mlops_imports()
    config_ok = test_config_files()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    print(f"   ML Libraries: {'✅' if ml_ok else '❌'}")
    print(f"   API Libraries: {'✅' if api_ok else '❌'}")
    print(f"   Streamlit Libraries: {'✅' if streamlit_ok else '❌'}")
    print(f"   MLOps Libraries: {'✅' if mlops_ok else '❌'}")
    print(f"   Configuration: {'✅' if config_ok else '❌'}")
    
    all_tests_passed = all([ml_ok, api_ok, streamlit_ok, mlops_ok, config_ok])
    
    if all_tests_passed:
        print("\n🎉 All tests passed! Your setup is ready.")
        print("\n📋 Next steps:")
        print("1. Download the dataset: kaggle datasets download -d parisrohan/credit-score-classification")
        print("2. Run: python src/data/preprocess.py")
        print("3. Run: python src/models/train.py")
        print("4. Start API: uvicorn src.api.main:app --host 0.0.0.0 --port 8000")
        print("5. Start Streamlit: cd streamlit_app && streamlit run app.py")
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        print("\n🔧 Troubleshooting:")
        print("1. Run: ./install.sh")
        print("2. Check: PYTHON_3.13_SETUP.md")
        print("3. Verify: requirements.txt")
    
    return all_tests_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 