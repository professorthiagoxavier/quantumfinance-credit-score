"""
Model evaluation module for credit score classification.
Provides comprehensive evaluation metrics and analysis.
"""

import pandas as pd
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, roc_auc_score, roc_curve
import matplotlib.pyplot as plt
import seaborn as sns
import json
import joblib
import yaml
import os
import logging
from typing import Dict, Any, Tuple
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CreditScoreEvaluator:
    """Evaluator for credit score classification model."""
    
    def __init__(self, config_path: str = "params.yaml"):
        """Initialize evaluator with configuration."""
        with open(config_path, 'r') as file:
            self.config = yaml.safe_load(file)
        
        self.model = None
        self.preprocessing_info = None
        
    def load_model(self, model_path: str, preprocessing_path: str):
        """Load trained model and preprocessing information."""
        logger.info(f"Loading model from {model_path}")
        
        # Load model
        self.model = joblib.load(model_path)
        
        # Load preprocessing info
        with open(preprocessing_path, 'r') as f:
            self.preprocessing_info = json.load(f)
        
        logger.info("Model and preprocessing info loaded successfully")
    
    def load_test_data(self, data_dir: str = "data/processed/") -> Tuple[pd.DataFrame, pd.Series]:
        """Load test data for evaluation."""
        logger.info("Loading test data")
        
        X_test = pd.read_csv(f"{data_dir}X_test.csv")
        y_test = pd.read_csv(f"{data_dir}y_test.csv").iloc[:, 0]
        
        logger.info(f"Loaded {len(X_test)} test samples")
        return X_test, y_test
    
    def make_predictions(self, X_test: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Make predictions on test data."""
        logger.info("Making predictions")
        
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)
        
        return y_pred, y_pred_proba
    
    def calculate_metrics(self, y_test: pd.Series, y_pred: np.ndarray, y_pred_proba: np.ndarray) -> Dict[str, Any]:
        """Calculate comprehensive evaluation metrics."""
        logger.info("Calculating evaluation metrics")
        
        # Basic metrics
        accuracy = accuracy_score(y_test, y_pred)
        
        # Classification report
        class_report = classification_report(y_test, y_pred, output_dict=True)
        
        # Confusion matrix
        conf_matrix = confusion_matrix(y_test, y_pred)
        
        # ROC AUC (for multiclass, calculate for each class)
        if len(np.unique(y_test)) > 2:
            # Multiclass ROC AUC
            roc_auc = roc_auc_score(y_test, y_pred_proba, multi_class='ovr')
        else:
            # Binary ROC AUC
            roc_auc = roc_auc_score(y_test, y_pred_proba[:, 1])
        
        # Per-class metrics
        per_class_metrics = {}
        for i, class_name in enumerate(self.preprocessing_info['target_classes']):
            # Use string representation of index for class_report access
            class_key = str(i)
            if class_key in class_report:
                per_class_metrics[class_name] = {
                    'precision': class_report[class_key]['precision'],
                    'recall': class_report[class_key]['recall'],
                    'f1_score': class_report[class_key]['f1-score'],
                    'support': class_report[class_key]['support']
                }
            else:
                # If class is not in predictions, set metrics to 0
                per_class_metrics[class_name] = {
                    'precision': 0.0,
                    'recall': 0.0,
                    'f1_score': 0.0,
                    'support': 0
                }
        
        metrics = {
            'accuracy': accuracy,
            'roc_auc': roc_auc,
            'classification_report': class_report,
            'confusion_matrix': conf_matrix.tolist(),
            'per_class_metrics': per_class_metrics,
            'macro_avg': {
                'precision': class_report['macro avg']['precision'],
                'recall': class_report['macro avg']['recall'],
                'f1_score': class_report['macro avg']['f1-score']
            },
            'weighted_avg': {
                'precision': class_report['weighted avg']['precision'],
                'recall': class_report['weighted avg']['recall'],
                'f1_score': class_report['weighted avg']['f1-score']
            }
        }
        
        return metrics
    
    def create_evaluation_plots(self, y_test: pd.Series, y_pred: np.ndarray, 
                               y_pred_proba: np.ndarray, output_dir: str = "experiments/") -> Dict[str, str]:
        """Create evaluation plots and save them."""
        logger.info("Creating evaluation plots")
        
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plot_paths = {}
        
        # 1. Confusion Matrix
        plt.figure(figsize=(10, 8))
        conf_matrix = confusion_matrix(y_test, y_pred)
        sns.heatmap(conf_matrix, annot=True, fmt='d', cmap='Blues',
                   xticklabels=self.preprocessing_info['target_classes'],
                   yticklabels=self.preprocessing_info['target_classes'])
        plt.title('Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        
        confusion_matrix_path = f"{output_dir}confusion_matrix_{timestamp}.png"
        plt.savefig(confusion_matrix_path, dpi=300, bbox_inches='tight')
        plt.close()
        plot_paths['confusion_matrix'] = confusion_matrix_path
        
        # 2. ROC Curves
        plt.figure(figsize=(12, 8))
        if len(self.preprocessing_info['target_classes']) > 2:
            # Multiclass ROC curves
            for i, class_name in enumerate(self.preprocessing_info['target_classes']):
                y_test_binary = (y_test == i).astype(int)
                fpr, tpr, _ = roc_curve(y_test_binary, y_pred_proba[:, i])
                roc_auc = roc_auc_score(y_test_binary, y_pred_proba[:, i])
                plt.plot(fpr, tpr, label=f'{class_name} (AUC = {roc_auc:.3f})')
        else:
            # Binary ROC curve
            fpr, tpr, _ = roc_curve(y_test, y_pred_proba[:, 1])
            roc_auc = roc_auc_score(y_test, y_pred_proba[:, 1])
            plt.plot(fpr, tpr, label=f'ROC Curve (AUC = {roc_auc:.3f})')
        
        plt.plot([0, 1], [0, 1], 'k--', label='Random')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curves')
        plt.legend(loc="lower right")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        roc_curves_path = f"{output_dir}roc_curves_{timestamp}.png"
        plt.savefig(roc_curves_path, dpi=300, bbox_inches='tight')
        plt.close()
        plot_paths['roc_curves'] = roc_curves_path
        
        # 3. Feature Importance (if available)
        if hasattr(self.model, 'feature_importances_'):
            plt.figure(figsize=(12, 8))
            feature_importance = pd.DataFrame({
                'feature': self.preprocessing_info['feature_names'],
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=True)
            
            plt.barh(range(len(feature_importance)), feature_importance['importance'])
            plt.yticks(range(len(feature_importance)), feature_importance['feature'])
            plt.xlabel('Feature Importance')
            plt.title('Feature Importance')
            plt.tight_layout()
            
            feature_importance_path = f"{output_dir}feature_importance_{timestamp}.png"
            plt.savefig(feature_importance_path, dpi=300, bbox_inches='tight')
            plt.close()
            plot_paths['feature_importance'] = feature_importance_path
        
        # 4. Prediction Distribution
        plt.figure(figsize=(10, 6))
        prediction_counts = pd.Series(y_pred).value_counts().sort_index()
        plt.bar(range(len(prediction_counts)), prediction_counts.values)
        plt.xticks(range(len(prediction_counts)), self.preprocessing_info['target_classes'])
        plt.xlabel('Predicted Class')
        plt.ylabel('Count')
        plt.title('Prediction Distribution')
        plt.tight_layout()
        
        prediction_dist_path = f"{output_dir}prediction_distribution_{timestamp}.png"
        plt.savefig(prediction_dist_path, dpi=300, bbox_inches='tight')
        plt.close()
        plot_paths['prediction_distribution'] = prediction_dist_path
        
        return plot_paths
    
    def generate_evaluation_report(self, metrics: Dict[str, Any], plot_paths: Dict[str, str], 
                                 output_dir: str = "experiments/") -> str:
        """Generate a comprehensive evaluation report."""
        logger.info("Generating evaluation report")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = f"{output_dir}evaluation_report_{timestamp}.html"
        
        # Create HTML report
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Credit Score Model Evaluation Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; padding: 20px; border: 1px solid #ddd; border-radius: 5px; }}
                .metric {{ display: inline-block; margin: 10px; padding: 10px; background-color: #e8f4f8; border-radius: 3px; }}
                .plot {{ text-align: center; margin: 20px 0; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Credit Score Classification Model Evaluation Report</h1>
                <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Model Version:</strong> {self.preprocessing_info.get('model_version', 'Unknown')}</p>
            </div>
            
            <div class="section">
                <h2>Overall Performance Metrics</h2>
                <div class="metric"><strong>Accuracy:</strong> {metrics['accuracy']:.4f}</div>
                <div class="metric"><strong>ROC AUC:</strong> {metrics['roc_auc']:.4f}</div>
                <div class="metric"><strong>Macro F1:</strong> {metrics['macro_avg']['f1_score']:.4f}</div>
                <div class="metric"><strong>Weighted F1:</strong> {metrics['weighted_avg']['f1_score']:.4f}</div>
            </div>
            
            <div class="section">
                <h2>Per-Class Performance</h2>
                <table>
                    <tr>
                        <th>Class</th>
                        <th>Precision</th>
                        <th>Recall</th>
                        <th>F1-Score</th>
                        <th>Support</th>
                    </tr>
        """
        
        for class_name, class_metrics in metrics['per_class_metrics'].items():
            html_content += f"""
                    <tr>
                        <td>{class_name}</td>
                        <td>{class_metrics['precision']:.4f}</td>
                        <td>{class_metrics['recall']:.4f}</td>
                        <td>{class_metrics['f1_score']:.4f}</td>
                        <td>{class_metrics['support']}</td>
                    </tr>
            """
        
        html_content += """
                </table>
            </div>
        """
        
        # Add plots
        for plot_name, plot_path in plot_paths.items():
            html_content += f"""
            <div class="section">
                <h2>{plot_name.replace('_', ' ').title()}</h2>
                <div class="plot">
                    <img src="{os.path.basename(plot_path)}" alt="{plot_name}" style="max-width: 100%;">
                </div>
            </div>
            """
        
        html_content += """
        </body>
        </html>
        """
        
        with open(report_path, 'w') as f:
            f.write(html_content)
        
        logger.info(f"Evaluation report saved to {report_path}")
        return report_path
    
    def save_evaluation_results(self, metrics: Dict[str, Any], output_dir: str = "experiments/"):
        """Save evaluation results to JSON file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_path = f"{output_dir}evaluation_results_{timestamp}.json"
        
        # Add metadata
        results = {
            'evaluation_timestamp': timestamp,
            'model_version': self.preprocessing_info.get('model_version', 'Unknown'),
            'metrics': metrics
        }
        
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"Evaluation results saved to {results_path}")


def main():
    """Main function to run the evaluation pipeline."""
    # Initialize evaluator
    evaluator = CreditScoreEvaluator()
    
    # Find the latest model
    models_dir = "models/"
    model_files = [f for f in os.listdir(models_dir) if f.endswith('.joblib')]
    
    if not model_files:
        logger.error("No trained models found in models/ directory")
        return
    
    # Use the most recent model
    latest_model = sorted(model_files)[-1]
    model_path = f"{models_dir}{latest_model}"
    preprocessing_path = f"{models_dir}{latest_model.replace('.joblib', '_preprocessing.json')}"
    
    logger.info(f"Evaluating model: {latest_model}")
    
    # Load model
    evaluator.load_model(model_path, preprocessing_path)
    
    # Load test data
    X_test, y_test = evaluator.load_test_data()
    
    # Make predictions
    y_pred, y_pred_proba = evaluator.make_predictions(X_test)
    
    # Calculate metrics
    metrics = evaluator.calculate_metrics(y_test, y_pred, y_pred_proba)
    
    # Create plots
    plot_paths = evaluator.create_evaluation_plots(y_test, y_pred, y_pred_proba)
    
    # Generate report
    report_path = evaluator.generate_evaluation_report(metrics, plot_paths)
    
    # Save results
    evaluator.save_evaluation_results(metrics)
    
    # Print summary
    print("\n" + "="*50)
    print("EVALUATION SUMMARY")
    print("="*50)
    print(f"Model: {latest_model}")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"ROC AUC: {metrics['roc_auc']:.4f}")
    print(f"Macro F1: {metrics['macro_avg']['f1_score']:.4f}")
    print(f"Report: {report_path}")
    print("="*50)


if __name__ == "__main__":
    main() 