import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0' 
import pandas as pd
import numpy as np
import tensorflow as tf
import logging
tf.get_logger().setLevel(logging.ERROR)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix
from faker import Faker
import random


class AdvancedFraudDetector:
    def __init__(self, dataset_path=None):
        """
        Initialize Advanced Fraud Detector with optional dataset
        
        :param dataset_path: Path to the e-commerce transactions dataset
        """
        self.faker = Faker()
        self.model = None
        self.preprocessor = None
        
        # If a dataset path is provided, load it
        if dataset_path:
            self.dataset = pd.read_csv(dataset_path)
        else:
            # Generate synthetic dataset if no path is provided
            self.dataset = self.generate_synthetic_dataset()
    
    def generate_synthetic_dataset(self, num_samples=100):
        """
        Generate synthetic transaction data for fraud detection
        
        :param num_samples: Number of synthetic transactions to generate
        :return: Pandas DataFrame with synthetic transaction data
        """
        data = []
        for _ in range(num_samples):
            # Simulate different transaction characteristics
            transaction_amount = abs(np.random.normal(500, 200))
            time_since_last_transaction = abs(np.random.normal(24, 12))
            purchase_frequency = abs(np.random.normal(3, 1))
            
            # Randomly assign fraud probability
            is_fraud = 1 if random.random() < 0.1 else 0  # 10% fraud rate
            
            # Generate additional features
            transaction = {
                'transaction_amount': transaction_amount,
                'time_since_last_transaction': time_since_last_transaction,
                'purchase_frequency': purchase_frequency,
                'device_used': random.choice(['mobile', 'desktop', 'tablet']),
                'geographic_location': self.faker.country_code(),
                'merchant_category': random.choice(['retail', 'electronics', 'travel', 'dining']),
                'is_first_transaction': random.choice([0, 1]),
                'transaction_hour': random.randint(0, 23),
                'is_fraud': is_fraud
            }
            data.append(transaction)
        
        return pd.DataFrame(data)
    
    def create_preprocessor(self):
        """
        Create a preprocessing pipeline for the dataset
        """
        # Identify numeric and categorical columns
        numeric_features = [
            'transaction_amount', 
            'time_since_last_transaction', 
            'purchase_frequency',
            'is_first_transaction',
            'transaction_hour'
        ]
        categorical_features = [
            'device_used', 
            'geographic_location', 
            'merchant_category'
        ]
        
        # Create preprocessor with numeric scaling and categorical encoding
        preprocessor = ColumnTransformer(
            transformers=[
                ('num', StandardScaler(), numeric_features),
                ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
            ])
        
        return preprocessor
    
    def preprocess_data(self):
        """
        Preprocess the transaction data
        
        Returns:
        X (features), y (fraud label)
        """
        # Create preprocessor
        self.preprocessor = self.create_preprocessor()
        
        # Separate features and target
        X = self.dataset.drop('is_fraud', axis=1)
        y = self.dataset['is_fraud']
        
        # Split the data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Fit and transform the data
        X_train_processed = self.preprocessor.fit_transform(X_train)
        X_test_processed = self.preprocessor.transform(X_test)
        
        return X_train_processed, X_test_processed, y_train, y_test
    
    def build_model(self, input_shape):
        """
        Build Neural Network for Fraud Detection
        
        :param input_shape: Shape of the input features
        """
        self.model = tf.keras.Sequential([
            # Input layer with dropout for regularization
            tf.keras.layers.Input(shape=input_shape),
            tf.keras.layers.Dropout(0.3),
            
            # Hidden layers with batch normalization and dropout
            tf.keras.layers.Dense(128, activation='relu'),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.Dropout(0.4),
            
            tf.keras.layers.Dense(64, activation='relu'),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.Dropout(0.3),
            
            tf.keras.layers.Dense(32, activation='relu'),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.Dropout(0.2),
            
            # Output layer with sigmoid activation for binary classification
            tf.keras.layers.Dense(1, activation='sigmoid')
        ])
        
        # Advanced optimizer with learning rate scheduling
        optimizer = tf.keras.optimizers.Adam(
            learning_rate=tf.keras.optimizers.schedules.ExponentialDecay(
                initial_learning_rate=0.001,
                decay_steps=10000,
                decay_rate=0.9
            )
        )
        
        # Compile the model with class weights to handle imbalanced data
        self.model.compile(
            optimizer=optimizer,
            loss='binary_crossentropy',
            metrics=['accuracy', 
                     tf.keras.metrics.Precision(), 
                     tf.keras.metrics.Recall()]
        )
    
    def train_model(self, X_train, X_test, y_train, y_test):
        """
        Train the fraud detection model with advanced callbacks
        """
        # Calculate class weights to handle imbalanced dataset
        class_weights = {
            0: 1.0,  # Normal transactions
            1: len(y_train[y_train == 0]) / len(y_train[y_train == 1])  # Fraud transactions
        }
        
        # Early stopping and model checkpoint callbacks
        early_stopping = tf.keras.callbacks.EarlyStopping(
            monitor='val_loss', 
            patience=10, 
            restore_best_weights=True
        )
        
        model_checkpoint = tf.keras.callbacks.ModelCheckpoint(
            'best_fraud_model.h5', 
            save_best_only=True, 
            monitor='val_accuracy'
        )
        
        # Train the model
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=100,
            batch_size=64,
            class_weight=class_weights,
            callbacks=[early_stopping, model_checkpoint],
            verbose=1
        )
        
        # Evaluate the model
        y_pred = (self.model.predict(X_test) > 0.5).astype(int)
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        print("\nConfusion Matrix:")
        print(cm)
        
        return history
    
    def predict_fraud(self, transaction_data):
        """
        Predict if a transaction is fraudulent
        
        :param transaction_data: New transaction features
        :return: Fraud probability
        """
        # Preprocess the transaction data
        processed_data = self.preprocessor.transform(transaction_data)
        
        # Predict fraud probability
        prediction = self.model.predict(processed_data)
        return prediction[0][0]
    
    def save_model(self, path='fraud_detection_model.h5'):
        """
        Save trained model and preprocessor
        """
        # Save model
        self.model.save(path)
        
        # Save preprocessor using joblib
        import joblib
        joblib.dump(self.preprocessor, 'fraud_preprocessor.joblib')
    
    def load_model(self, model_path='fraud_detection_model.h5', preprocessor_path='fraud_preprocessor.joblib'):
        """
        Load pre-trained model and preprocessor
        """
        import joblib
        
        # Load model
        self.model = tf.keras.models.load_model(model_path)
        
        # Load preprocessor
        self.preprocessor = joblib.load(preprocessor_path)

# Example Usage
def main():
    # Initialize the Fraud Detector with synthetic data
    detector = AdvancedFraudDetector()
    
    # Preprocess the data
    X_train, X_test, y_train, y_test = detector.preprocess_data()
    
    # Build the model
    detector.build_model(input_shape=X_train.shape[1:])
    
    # Train the model
    history = detector.train_model(X_train, X_test, y_train, y_test)
    
    # Save the trained model
    detector.save_model()
    
    # Example of predicting a new transaction
    new_transaction = pd.DataFrame({
        'transaction_amount': [750],
        'time_since_last_transaction': [48],
        'purchase_frequency': [2],
        'device_used': ['mobile'],
        'geographic_location': ['US'],
        'merchant_category': ['electronics'],
        'is_first_transaction': [0],
        'transaction_hour': [14]
    })
    
    fraud_probability = detector.predict_fraud(new_transaction)
    print(f"\nFraud Probability for New Transaction: {fraud_probability:.2%}")

if __name__ == '__main__':
    main()