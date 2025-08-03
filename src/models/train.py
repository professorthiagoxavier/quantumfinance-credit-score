"""
Model training module for credit score classification.
Includes MLflow integration for experiment tracking and model versioning.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import mlflow
import mlflow.sklearn
import yaml
import json
import os
import logging
from datetime import datetime
from typing import Dict, Any, Tuple
import joblib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CreditScoreTrainer:
    """Trainer for credit score classification model."""
    
    def __init__(self, config_path: str = "params.yaml"):
        """Initialize trainer with configuration."""
        with open(config_path, 'r') as file:
            self.config = yaml.safe_load(file)
        
        # Set up MLflow
        mlflow.set_tracking_uri(self.config['mlflow']['tracking_uri'])
        mlflow.set_experiment(self.config['mlflow']['experiment_name'])
        
        self.model = None
        self.model_info = {}
        
    def load_processed_data(self, data_dir: str = "data/processed/") -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
        """Load processed training and testing data."""
        logger.info("Loading processed data")
        
        X_train = pd.read_csv(f"{data_dir}X_train.csv")
        X_test = pd.read_csv(f"{data_dir}X_test.csv")
        y_train = pd.read_csv(f"{data_dir}y_train.csv").iloc[:, 0]
        y_test = pd.read_csv(f"{data_dir}y_test.csv").iloc[:, 0]
        
        logger.info(f"Loaded {len(X_train)} training samples and {len(X_test)} test samples")
        return X_train, X_test, y_train, y_test
    
    def create_model(self) -> RandomForestClassifier:
        """Create and configure the model."""
        logger.info("Creating Random Forest model")
        
        model_params = self.config['model']
        model = RandomForestClassifier(
            n_estimators=model_params['n_estimators'],
            max_depth=model_params['max_depth'],
            min_samples_split=model_params['min_samples_split'],
            min_samples_leaf=model_params['min_samples_leaf'],
            random_state=model_params['random_state'],
            n_jobs=-1
        )
        
        return model
    
    def train_model(self, X_train: pd.DataFrame, y_train: pd.Series) -> RandomForestClassifier:
        """Train the model with MLflow tracking."""
        logger.info("Starting model training with MLflow tracking")
        
        # Start MLflow run
        with mlflow.start_run():
            # Log parameters
            mlflow.log_params(self.config['model'])
            mlflow.log_params(self.config['preprocessing'])
            
            # Create and train model
            model = self.create_model()
            model.fit(X_train, y_train)
            
            # Log model
            mlflow.sklearn.log_model(model, "model")
            
            # Log training metrics
            train_accuracy = model.score(X_train, y_train)
            mlflow.log_metric("train_accuracy", train_accuracy)
            
            # Log feature importance
            feature_importance = dict(zip(X_train.columns, model.feature_importances_))
            mlflow.log_dict(feature_importance, "feature_importance.json")
            
            # Log run info
            run_info = {
                'run_id': mlflow.active_run().info.run_id,
                'experiment_id': mlflow.active_run().info.experiment_id,
                'status': mlflow.active_run().info.status,
                'start_time': mlflow.active_run().info.start_time,
                'end_time': mlflow.active_run().info.end_time
            }
            
            self.model = model
            self.model_info = run_info
            
            logger.info(f"Model training completed. Train accuracy: {train_accuracy:.4f}")
            logger.info(f"MLflow run ID: {run_info['run_id']}")
            
            return model
    
    def evaluate_model(self, model: RandomForestClassifier, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, Any]:
        """Evaluate the trained model."""
        logger.info("Evaluating model performance")
        
        # Make predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)
        
        # Calculate metrics
        test_accuracy = accuracy_score(y_test, y_pred)
        
        # Get classification report
        class_report = classification_report(y_test, y_pred, output_dict=True)
        
        # Get confusion matrix
        conf_matrix = confusion_matrix(y_test, y_pred)
        
        # Log metrics to MLflow
        with mlflow.start_run(run_id=self.model_info['run_id']):
            mlflow.log_metric("test_accuracy", test_accuracy)
            mlflow.log_metric("precision_macro", class_report['macro avg']['precision'])
            mlflow.log_metric("recall_macro", class_report['macro avg']['recall'])
            mlflow.log_metric("f1_macro", class_report['macro avg']['f1-score'])
            
            # Log confusion matrix as artifact
            import matplotlib.pyplot as plt
            import seaborn as sns
            
            plt.figure(figsize=(8, 6))
            sns.heatmap(conf_matrix, annot=True, fmt='d', cmap='Blues')
            plt.title('Confusion Matrix')
            plt.ylabel('True Label')
            plt.xlabel('Predicted Label')
            plt.tight_layout()
            
            confusion_matrix_path = "confusion_matrix.png"
            plt.savefig(confusion_matrix_path)
            mlflow.log_artifact(confusion_matrix_path)
            plt.close()
            
            # Remove temporary file
            os.remove(confusion_matrix_path)
        
        evaluation_results = {
            'test_accuracy': test_accuracy,
            'classification_report': class_report,
            'confusion_matrix': conf_matrix.tolist(),
            'predictions': y_pred.tolist(),
            'prediction_probabilities': y_pred_proba.tolist()
        }
        
        logger.info(f"Model evaluation completed. Test accuracy: {test_accuracy:.4f}")
        return evaluation_results
    
    def save_model(self, model: RandomForestClassifier, model_dir: str = "models/") -> str:
        """Save the trained model and preprocessing artifacts."""
        logger.info("Saving model and artifacts")
        
        os.makedirs(model_dir, exist_ok=True)
        
        # Generate model version
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_version = f"model_v1_{timestamp}"
        
        # Save model
        model_path = f"{model_dir}{model_version}.joblib"
        joblib.dump(model, model_path)
        
        # Save preprocessing info
        preprocessing_info_path = f"{model_dir}{model_version}_preprocessing.json"
        with open("data/processed/preprocessing_info.json", 'r') as f:
            preprocessing_info = json.load(f)
        
        # Add model info
        preprocessing_info['model_info'] = self.model_info
        preprocessing_info['model_version'] = model_version
        preprocessing_info['training_timestamp'] = timestamp
        
        with open(preprocessing_info_path, 'w') as f:
            json.dump(preprocessing_info, f, indent=2)
        
        # Create model metadata
        metadata = {
            'model_version': model_version,
            'model_type': 'RandomForestClassifier',
            'training_timestamp': timestamp,
            'mlflow_run_id': self.model_info['run_id'],
            'feature_names': preprocessing_info['feature_names'],
            'target_classes': preprocessing_info['target_classes'],
            'model_path': model_path,
            'preprocessing_path': preprocessing_info_path
        }
        
        metadata_path = f"{model_dir}{model_version}_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Model saved as {model_version}")
        return model_version
    
    def register_model(self, model: RandomForestClassifier, model_name: str = "credit-score-classifier"):
        """Register model in MLflow Model Registry."""
        logger.info("Registering model in MLflow Model Registry")
        
        try:
            # Register model
            model_uri = f"runs:/{self.model_info['run_id']}/model"
            registered_model = mlflow.register_model(
                model_uri=model_uri,
                name=model_name
            )
            
            logger.info(f"Model registered successfully: {registered_model.name} (version {registered_model.version})")
            return registered_model
            
        except Exception as e:
            logger.warning(f"Failed to register model: {e}")
            return None


def main():
    """Main function to run the training pipeline."""
    # Initialize trainer
    trainer = CreditScoreTrainer()
    
    # Load processed data
    X_train, X_test, y_train, y_test = trainer.load_processed_data()
    
    # Train model
    model = trainer.train_model(X_train, y_train)
    
    # Evaluate model
    evaluation_results = trainer.evaluate_model(model, X_test, y_test)
    
    # Save model
    model_version = trainer.save_model(model)
    
    # Register model (optional)
    registered_model = trainer.register_model(model)
    
    # Save evaluation results
    with open(f"models/{model_version}_evaluation.json", 'w') as f:
        json.dump(evaluation_results, f, indent=2)
    
    logger.info("Training pipeline completed successfully!")
    logger.info(f"Model version: {model_version}")
    logger.info(f"Test accuracy: {evaluation_results['test_accuracy']:.4f}")


if __name__ == "__main__":
    main() 