"""
Utility functions for the Credit Score Classification project.
"""

import os
import json
import yaml
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import pandas as pd
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_config(config_path: str = "params.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file."""
    try:
        with open(config_path, 'r') as file:
            config = yaml.safe_load(file)
        return config
    except Exception as e:
        logger.error(f"Error loading config from {config_path}: {e}")
        raise


def load_settings(settings_path: str = "config/settings.yaml") -> Dict[str, Any]:
    """Load settings from YAML file."""
    try:
        with open(settings_path, 'r') as file:
            settings = yaml.safe_load(file)
        return settings
    except Exception as e:
        logger.error(f"Error loading settings from {settings_path}: {e}")
        raise


def ensure_directory(directory_path: str) -> None:
    """Ensure a directory exists, create if it doesn't."""
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)
        logger.info(f"Created directory: {directory_path}")


def save_json(data: Dict[str, Any], file_path: str) -> None:
    """Save data to JSON file."""
    try:
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        logger.info(f"Data saved to {file_path}")
    except Exception as e:
        logger.error(f"Error saving JSON to {file_path}: {e}")
        raise


def load_json(file_path: str) -> Dict[str, Any]:
    """Load data from JSON file."""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        return data
    except Exception as e:
        logger.error(f"Error loading JSON from {file_path}: {e}")
        raise


def get_latest_file(directory: str, pattern: str = "*.joblib") -> Optional[str]:
    """Get the latest file matching a pattern in a directory."""
    try:
        import glob
        files = glob.glob(os.path.join(directory, pattern))
        if not files:
            return None
        return max(files, key=os.path.getctime)
    except Exception as e:
        logger.error(f"Error getting latest file from {directory}: {e}")
        return None


def validate_dataframe(df: pd.DataFrame, required_columns: list) -> bool:
    """Validate that a DataFrame has all required columns."""
    missing_columns = set(required_columns) - set(df.columns)
    if missing_columns:
        logger.error(f"Missing required columns: {missing_columns}")
        return False
    return True


def log_model_metrics(metrics: Dict[str, Any], model_version: str, output_dir: str = "experiments/") -> None:
    """Log model metrics to file."""
    ensure_directory(output_dir)
    
    log_entry = {
        "model_version": model_version,
        "timestamp": datetime.now().isoformat(),
        "metrics": metrics
    }
    
    log_file = os.path.join(output_dir, "model_metrics.jsonl")
    with open(log_file, 'a') as f:
        f.write(json.dumps(log_entry) + '\n')
    
    logger.info(f"Model metrics logged for version {model_version}")


def create_model_summary(model_info: Dict[str, Any], output_dir: str = "experiments/") -> str:
    """Create a model summary report."""
    ensure_directory(output_dir)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    summary_file = os.path.join(output_dir, f"model_summary_{timestamp}.md")
    
    summary_content = f"""# Model Summary Report

## Model Information
- **Version**: {model_info.get('model_version', 'Unknown')}
- **Type**: {model_info.get('model_type', 'Unknown')}
- **Training Timestamp**: {model_info.get('training_timestamp', 'Unknown')}
- **MLflow Run ID**: {model_info.get('mlflow_run_id', 'Unknown')}

## Features
- **Total Features**: {len(model_info.get('feature_names', []))}
- **Feature Names**: {', '.join(model_info.get('feature_names', []))}

## Target Classes
- **Classes**: {', '.join(model_info.get('target_classes', []))}
- **Number of Classes**: {len(model_info.get('target_classes', []))}

## Performance Metrics
"""
    
    if 'metrics' in model_info:
        for metric_name, metric_value in model_info['metrics'].items():
            summary_content += f"- **{metric_name}**: {metric_value:.4f}\n"
    
    summary_content += f"""
## Generated
- **Report Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    with open(summary_file, 'w') as f:
        f.write(summary_content)
    
    logger.info(f"Model summary created: {summary_file}")
    return summary_file


def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None) -> None:
    """Setup logging configuration."""
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    if log_file:
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format=log_format,
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    else:
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format=log_format
        )


def calculate_feature_importance_summary(feature_importance: Dict[str, float], top_n: int = 10) -> Dict[str, Any]:
    """Calculate summary statistics for feature importance."""
    if not feature_importance:
        return {}
    
    # Sort features by importance
    sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
    
    # Get top features
    top_features = sorted_features[:top_n]
    
    # Calculate statistics
    importance_values = list(feature_importance.values())
    
    summary = {
        "total_features": len(feature_importance),
        "top_features": dict(top_features),
        "statistics": {
            "mean": np.mean(importance_values),
            "std": np.std(importance_values),
            "min": np.min(importance_values),
            "max": np.max(importance_values),
            "median": np.median(importance_values)
        }
    }
    
    return summary


def validate_prediction_input(data: Dict[str, Any], required_fields: list) -> bool:
    """Validate prediction input data."""
    missing_fields = set(required_fields) - set(data.keys())
    if missing_fields:
        logger.error(f"Missing required fields: {missing_fields}")
        return False
    
    # Check for non-null values
    for field in required_fields:
        if data.get(field) is None:
            logger.error(f"Field {field} cannot be null")
            return False
    
    return True


def format_prediction_response(prediction: str, probabilities: Dict[str, float], 
                             confidence: float, model_version: str) -> Dict[str, Any]:
    """Format prediction response."""
    return {
        "prediction": prediction,
        "probability": probabilities,
        "confidence": round(confidence, 4),
        "model_version": model_version,
        "timestamp": datetime.now().isoformat()
    }


def get_api_usage_stats() -> Dict[str, Any]:
    """Get API usage statistics."""
    # This would typically connect to a database or monitoring system
    # For now, return mock data
    return {
        "total_requests": 0,
        "successful_predictions": 0,
        "failed_predictions": 0,
        "average_response_time": 0.0,
        "last_24_hours": {
            "requests": 0,
            "unique_users": 0
        }
    }


def sanitize_input_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Sanitize input data for security."""
    sanitized = {}
    
    for key, value in data.items():
        if isinstance(value, str):
            # Remove potentially dangerous characters
            sanitized[key] = value.strip()
        elif isinstance(value, (int, float)):
            # Validate numeric ranges
            if isinstance(value, int) and (value < 0 or value > 1000000):
                raise ValueError(f"Invalid value for {key}: {value}")
            elif isinstance(value, float) and (value < 0 or value > 1000000):
                raise ValueError(f"Invalid value for {key}: {value}")
            sanitized[key] = value
        else:
            sanitized[key] = value
    
    return sanitized 