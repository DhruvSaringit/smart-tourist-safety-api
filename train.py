"""
Model Training Script for Tourist Safety Score Prediction
Trains RandomForestRegressor on synthetic Northeast India data
"""

import pandas as pd
import numpy as np
import pickle
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib

class SafetyModelTrainer:
 
    
    def __init__(self, data_path="data/ne_synthetic_data.csv", model_path="models/"):
        self.data_path = data_path
        self.model_path = model_path
        self.model = None
        self.label_encoders = {}
        self.feature_columns = []
        self.target_column = "safety_score"
        
       
        os.makedirs(model_path, exist_ok=True)
    
    def load_data(self):
        
        print(f"Loading data from {self.data_path}...")
        self.df = pd.read_csv(self.data_path)
        print(f"Loaded {len(self.df)} rows with {len(self.df.columns)} columns")
        return self.df
    
    def prepare_features(self):
        """Prepare features for training"""
        print("Preparing features...")
        
        
        categorical_columns = [
            'time_of_day', 'weather', 'terrain_risk', 'crowd_density', 
            'infrastructure_quality', 'speed_pattern', 'gender'
        ]
        
        
        numerical_columns = [
            'lat', 'lon', 'crime_rate', 'past_incidents', 'battery_level',
            'deviation_km', 'inactivity_minutes', 'signal_loss_minutes',
            'age', 'group_size'
        ]
      
        boolean_columns = ['with_kids', 'health_flag']
        
        self.feature_columns = categorical_columns + numerical_columns + boolean_columns
        
        df_features = self.df.copy()
        
        
        for col in categorical_columns:
            if col in df_features.columns:
                le = LabelEncoder()
                df_features[f'{col}_encoded'] = le.fit_transform(df_features[col].astype(str))
                self.label_encoders[col] = le
                print(f"Encoded {col}: {le.classes_}")
        
        encoded_categorical = [f'{col}_encoded' for col in categorical_columns]
        self.feature_columns = encoded_categorical + numerical_columns + boolean_columns
        
        state_dummies = pd.get_dummies(df_features['state'], prefix='state')
        df_features = pd.concat([df_features, state_dummies], axis=1)
        
        
        state_columns = [col for col in state_dummies.columns]
        self.feature_columns.extend(state_columns)
        
     
        df_features['is_solo'] = (df_features['group_size'] == 1).astype(int)
        df_features['is_elderly'] = (df_features['age'] > 60).astype(int)
        df_features['is_young'] = (df_features['age'] < 18).astype(int)
        df_features['is_female'] = (df_features['gender'] == 'F').astype(int)
        df_features['is_night'] = (df_features['time_of_day'] == 'night').astype(int)
        df_features['is_high_crime'] = (df_features['crime_rate'] > 5).astype(int)
        df_features['is_risky_terrain'] = df_features['terrain_risk'].isin(['landslide_prone', 'hilly']).astype(int)
        df_features['is_bad_weather'] = df_features['weather'].isin(['heavy_rain', 'storm']).astype(int)
        df_features['is_low_battery'] = (df_features['battery_level'] < 20).astype(int)
        df_features['is_poor_infrastructure'] = (df_features['infrastructure_quality'] == 'poor').astype(int)
        
       
        derived_features = [
            'is_solo', 'is_elderly', 'is_young', 'is_female', 'is_night',
            'is_high_crime', 'is_risky_terrain', 'is_bad_weather', 
            'is_low_battery', 'is_poor_infrastructure'
        ]
        self.feature_columns.extend(derived_features)
        
        
        self.df_processed = df_features
        
        print(f"Total features: {len(self.feature_columns)}")
        print(f"Feature columns: {self.feature_columns}")
        
        return df_features
    
    def train_model(self, test_size=0.2, random_state=42):
        """Train the RandomForestRegressor model"""
        print("Training RandomForestRegressor model...")
        
       
        X = self.df_processed[self.feature_columns]
        y = self.df_processed[self.target_column]
        
        print(f"Feature matrix shape: {X.shape}")
        print(f"Target vector shape: {y.shape}")
        
    
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
   
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=random_state,
            n_jobs=-1
        )
        
        self.model.fit(X_train, y_train)
        
        y_pred_train = self.model.predict(X_train)
        y_pred_test = self.model.predict(X_test)
        
       
        train_mse = mean_squared_error(y_train, y_pred_train)
        test_mse = mean_squared_error(y_test, y_pred_test)
        train_r2 = r2_score(y_train, y_pred_train)
        test_r2 = r2_score(y_test, y_pred_test)
        train_mae = mean_absolute_error(y_train, y_pred_train)
        test_mae = mean_absolute_error(y_test, y_pred_test)
        
        print("\nModel Performance:")
        print(f"Training MSE: {train_mse:.4f}")
        print(f"Test MSE: {test_mse:.4f}")
        print(f"Training R²: {train_r2:.4f}")
        print(f"Test R²: {test_r2:.4f}")
        print(f"Training MAE: {train_mae:.4f}")
        print(f"Test MAE: {test_mae:.4f}")
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nTop 10 Most Important Features:")
        print(feature_importance.head(10))
        
        return {
            'train_mse': train_mse,
            'test_mse': test_mse,
            'train_r2': train_r2,
            'test_r2': test_r2,
            'train_mae': train_mae,
            'test_mae': test_mae,
            'feature_importance': feature_importance
        }
    
    def save_model(self):
        """Save the trained model and encoders"""
        print("Saving model and encoders...")
        
        # Savemodel
        model_file = os.path.join(self.model_path, "safety_model.pkl")
        joblib.dump(self.model, model_file)
        print(f"Model saved to {model_file}")
        
        # Saveencoders
        encoders_file = os.path.join(self.model_path, "label_encoders.pkl")
        with open(encoders_file, 'wb') as f:
            pickle.dump(self.label_encoders, f)
        print(f"Encoders saved to {encoders_file}")
        
        
        features_file = os.path.join(self.model_path, "feature_columns.pkl")
        with open(features_file, 'wb') as f:
            pickle.dump(self.feature_columns, f)
        print(f"Feature columns saved to {features_file}")
        
       
        metadata = {
            'feature_columns': self.feature_columns,
            'target_column': self.target_column,
            'model_type': 'RandomForestRegressor',
            'n_estimators': 100,
            'max_depth': 15,
            'min_samples_split': 5,
            'min_samples_leaf': 2
        }
        
        metadata_file = os.path.join(self.model_path, "model_metadata.pkl")
        with open(metadata_file, 'wb') as f:
            pickle.dump(metadata, f)
        print(f"Model metadata saved to {metadata_file}")
    
    def load_model(self):
        """Load the trained model and encoders"""
        print("Loading model and encoders...")
        
      
        model_file = os.path.join(self.model_path, "safety_model.pkl")
        self.model = joblib.load(model_file)
        print(f"Model loaded from {model_file}")
      
        encoders_file = os.path.join(self.model_path, "label_encoders.pkl")
        with open(encoders_file, 'rb') as f:
            self.label_encoders = pickle.load(f)
        print(f"Encoders loaded from {encoders_file}")
        
        features_file = os.path.join(self.model_path, "feature_columns.pkl")
        with open(features_file, 'rb') as f:
            self.feature_columns = pickle.load(f)
        print(f"Feature columns loaded from {features_file}")
    
    def predict(self, data):
        """Make predictions on new data"""
        if self.model is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        
        return self.model.predict(data)
    
    def retrain_model(self, new_data_path=None):
        """Retrain model with new data"""
        if new_data_path:
            self.data_path = new_data_path
        
        print("Retraining model with new data...")
        self.load_data()
        self.prepare_features()
        metrics = self.train_model()
        self.save_model()
        
        return metrics

def main():
    """Main function to train the model"""
    print("Starting model training...")
    trainer = SafetyModelTrainer()
    trainer.load_data()
    trainer.prepare_features()

    metrics = trainer.train_model()
    trainer.save_model()
    
    print("\nModel training completed successfully!")
    print(f"Model saved to: {trainer.model_path}")
    return trainer, metrics
if __name__ == "__main__":
    trainer, metrics = main()



