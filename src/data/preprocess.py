"""
Data preprocessing module for credit score classification.
Handles data cleaning, feature engineering, and preparation for model training.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import yaml
import os
from typing import Tuple, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CreditScorePreprocessor:
    """Preprocessor for credit score classification data."""
    
    def __init__(self, config_path: str = "params.yaml"):
        """Initialize preprocessor with configuration."""
        with open(config_path, 'r') as file:
            self.config = yaml.safe_load(file)
        
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_names = []
        
    def load_data(self, file_path: str) -> pd.DataFrame:
        """Load the credit score dataset."""
        logger.info(f"Loading data from {file_path}")
        try:
            df = pd.read_csv(file_path)
            logger.info(f"Loaded {len(df)} records with {len(df.columns)} columns")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean the dataset by handling missing values and outliers."""
        logger.info("Starting data cleaning process")
        
        # Create a copy to avoid modifying original data
        df_clean = df.copy()
        
        # Handle missing values and ensure proper data types
        for col in df_clean.columns:
            if df_clean[col].isnull().sum() > 0:
                if df_clean[col].dtype == 'object':
                    # For categorical columns, fill with mode
                    mode_value = df_clean[col].mode()
                    if len(mode_value) > 0:
                        df_clean[col] = df_clean[col].fillna(mode_value[0])
                    else:
                        df_clean[col] = df_clean[col].fillna('Unknown')
                else:
                    # For numerical columns, fill with median
                    df_clean[col] = df_clean[col].fillna(df_clean[col].median())
        
        # Ensure numerical columns are properly typed
        numerical_cols = self.config['features']['numerical_columns']
        for col in numerical_cols:
            if col in df_clean.columns:
                try:
                    df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                    # Fill any NaN values created by conversion
                    if df_clean[col].isnull().sum() > 0:
                        df_clean[col] = df_clean[col].fillna(df_clean[col].median())
                except Exception as e:
                    logger.warning(f"Could not convert column {col} to numeric: {e}")
                    # Remove the column if it can't be converted
                    df_clean = df_clean.drop(columns=[col])
                    logger.info(f"Dropped column {col} due to conversion issues")
        
        # Clean specific columns
        # Handle 'Credit_History_Age' - extract years from string
        if 'Credit_History_Age' in df_clean.columns:
            df_clean['Credit_History_Age'] = df_clean['Credit_History_Age'].str.extract(r'(\d+)').astype(float)
        
        # Handle 'Payment_of_Min_Amount' - convert to binary
        if 'Payment_of_Min_Amount' in df_clean.columns:
            df_clean['Payment_of_Min_Amount'] = (df_clean['Payment_of_Min_Amount'] == 'Yes').astype(int)
        
        # Handle target column - clean Credit_Mix
        target_col = self.config['preprocessing']['target_column']
        if target_col in df_clean.columns:
            # Replace '_' with 'Unknown' or remove rows with '_'
            df_clean[target_col] = df_clean[target_col].replace('_', 'Unknown')
            # Remove rows where target is still missing
            df_clean = df_clean.dropna(subset=[target_col])
            logger.info(f"Cleaned target column {target_col}. Remaining records: {len(df_clean)}")
        
        # Remove outliers for numerical columns (using IQR method)
        # Only process columns that are already numeric
        numerical_cols = [col for col in self.config['features']['numerical_columns'] 
                         if col in df_clean.columns and pd.api.types.is_numeric_dtype(df_clean[col])]
        
        for col in numerical_cols:
            try:
                # Only process if we have enough data
                if len(df_clean) > 10:
                    Q1 = df_clean[col].quantile(0.25)
                    Q3 = df_clean[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    original_count = len(df_clean)
                    df_clean = df_clean[(df_clean[col] >= lower_bound) & (df_clean[col] <= upper_bound)]
                    removed_count = original_count - len(df_clean)
                    if removed_count > 0:
                        logger.info(f"Removed {removed_count} outliers from {col}. Remaining records: {len(df_clean)}")
            except Exception as e:
                logger.warning(f"Could not process outliers for column {col}: {e}")
                continue
        
        logger.info(f"Data cleaning completed. Remaining records: {len(df_clean)}")
        return df_clean
    
    def encode_categorical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical features using Label Encoding."""
        logger.info("Encoding categorical features")
        
        categorical_cols = self.config['features']['categorical_columns']
        df_encoded = df.copy()
        
        for col in categorical_cols:
            if col in df_encoded.columns:
                le = LabelEncoder()
                df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))
                self.label_encoders[col] = le
        
        return df_encoded
    
    def scale_numerical_features(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """Scale numerical features using StandardScaler."""
        logger.info("Scaling numerical features")
        
        numerical_cols = self.config['features']['numerical_columns']
        df_scaled = df.copy()
        
        if fit:
            df_scaled[numerical_cols] = self.scaler.fit_transform(df_scaled[numerical_cols])
        else:
            df_scaled[numerical_cols] = self.scaler.transform(df_scaled[numerical_cols])
        
        return df_scaled
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare features and target for model training."""
        logger.info("Preparing features and target")
        
        target_col = self.config['preprocessing']['target_column']
        
        # Create feature columns list
        feature_cols = (self.config['features']['categorical_columns'] + 
                       self.config['features']['numerical_columns'])
        
        # Filter columns that exist in the dataset
        available_features = [col for col in feature_cols if col in df.columns]
        
        X = df[available_features]
        y = df[target_col]
        
        # Encode target variable
        target_encoder = LabelEncoder()
        y_encoded = target_encoder.fit_transform(y)
        y = pd.Series(y_encoded, index=y.index, name=y.name)
        
        self.feature_names = available_features
        self.target_encoder = target_encoder
        
        logger.info(f"Prepared {len(available_features)} features for training")
        return X, y
    
    def split_data(self, X: pd.DataFrame, y: pd.Series) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
        """Split data into training and testing sets."""
        logger.info("Splitting data into train and test sets")
        
        test_size = self.config['preprocessing']['test_size']
        random_state = self.config['preprocessing']['random_state']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        logger.info(f"Train set: {len(X_train)} samples, Test set: {len(X_test)} samples")
        return X_train, X_test, y_train, y_test
    
    def save_processed_data(self, X_train: pd.DataFrame, X_test: pd.DataFrame, 
                          y_train: pd.Series, y_test: pd.Series, 
                          output_dir: str = "data/processed/"):
        """Save processed data to files."""
        logger.info("Saving processed data")
        
        os.makedirs(output_dir, exist_ok=True)
        
        X_train.to_csv(f"{output_dir}X_train.csv", index=False)
        X_test.to_csv(f"{output_dir}X_test.csv", index=False)
        y_train.to_csv(f"{output_dir}y_train.csv", index=False)
        y_test.to_csv(f"{output_dir}y_test.csv", index=False)
        
        logger.info(f"Processed data saved to {output_dir}")
    
    def get_preprocessing_info(self) -> Dict[str, Any]:
        """Get information about the preprocessing steps."""
        return {
            'feature_names': self.feature_names,
            'label_encoders': {k: v.classes_.tolist() for k, v in self.label_encoders.items()},
            'target_classes': self.target_encoder.classes_.tolist() if hasattr(self, 'target_encoder') else None,
            'scaler_params': {
                'mean_': self.scaler.mean_.tolist() if hasattr(self.scaler, 'mean_') else None,
                'scale_': self.scaler.scale_.tolist() if hasattr(self.scaler, 'scale_') else None
            }
        }


def main():
    """Main function to run the preprocessing pipeline."""
    # Initialize preprocessor
    preprocessor = CreditScorePreprocessor()
    
    # Load data
    raw_data_path = "data/raw/credit_score.csv"
    df = preprocessor.load_data(raw_data_path)
    
    # Clean data
    df_clean = preprocessor.clean_data(df)
    
    # Encode categorical features
    df_encoded = preprocessor.encode_categorical_features(df_clean)
    
    # Scale numerical features
    df_scaled = preprocessor.scale_numerical_features(df_encoded)
    
    # Prepare features and target
    X, y = preprocessor.prepare_features(df_scaled)
    
    # Split data
    X_train, X_test, y_train, y_test = preprocessor.split_data(X, y)
    
    # Save processed data
    preprocessor.save_processed_data(X_train, X_test, y_train, y_test)
    
    # Save preprocessing info
    import json
    with open("data/processed/preprocessing_info.json", 'w') as f:
        json.dump(preprocessor.get_preprocessing_info(), f, indent=2)
    
    logger.info("Preprocessing pipeline completed successfully!")


if __name__ == "__main__":
    main() 