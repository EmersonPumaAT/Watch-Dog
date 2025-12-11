"""
Módulo de detección de anomalías usando Isolation Forest
"""
import pandas as pd
import numpy as np
import pickle
import os
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import yaml


class AnomalyDetector:
    """Clase para detectar anomalías usando Isolation Forest"""
    
    def __init__(self, config_path: str = "config/detection.yaml"):
        """
        Inicializa el detector de anomalías
        
        Args:
            config_path: Ruta al archivo de configuración
        """
        self.config = self._load_config(config_path)
        self.model: Optional[IsolationForest] = None
        self.scaler: Optional[StandardScaler] = None
        self.feature_columns: List[str] = self.config['detection']['features']
        self.alert_threshold: float = self.config['detection']['alert_threshold']
    
    def _load_config(self, config_path: str) -> dict:
        """Carga la configuración desde YAML"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, pd.DataFrame]:
        """
        Prepara las características numéricas para el modelo
        
        Args:
            df: DataFrame con datos preprocesados
        
        Returns:
            Tupla con (features_array, metadata_df)
        """
        # Seleccionar características numéricas
        numeric_features = []
        for col in self.feature_columns:
            if col in df.columns:
                if df[col].dtype in ['int64', 'float64']:
                    numeric_features.append(col)
        
        if not numeric_features:
            raise ValueError("No se encontraron características numéricas válidas")
        
        # Extraer características
        X = df[numeric_features].copy()
        
        # Rellenar valores nulos
        X = X.fillna(0)
        
        # Guardar metadata para tracking (solo rep_GLSourceID para evitar duplicados)
        metadata = df[['rep_GLSourceID']].copy()
        
        return X.values, metadata
    
    def train(self, df: pd.DataFrame) -> None:
        """
        Entrena el modelo Isolation Forest
        
        Args:
            df: DataFrame con datos preprocesados para entrenamiento
        """
        print("🔧 Preparando características...")
        X, _ = self.prepare_features(df)
        
        print("📊 Escalando características...")
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        print("🎯 Entrenando Isolation Forest...")
        if_config = self.config['detection']['isolation_forest']
        self.model = IsolationForest(
            contamination=if_config['contamination'],
            random_state=if_config['random_state'],
            n_estimators=if_config['n_estimators']
        )
        self.model.fit(X_scaled)
        
        print("✅ Modelo entrenado exitosamente")
    
    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Predice anomalías en los datos
        
        Args:
            df: DataFrame con datos a analizar
        
        Returns:
            DataFrame con predicciones y scores
        """
        if self.model is None:
            raise ValueError("El modelo no ha sido entrenado. Llama a train() primero.")
        
        print("🔍 Detectando anomalías...")
        X, metadata = self.prepare_features(df)
        
        # Escalar características
        X_scaled = self.scaler.transform(X)
        
        # Predecir
        predictions = self.model.predict(X_scaled)
        scores = self.model.score_samples(X_scaled)
        
        # Crear DataFrame de resultados
        results = metadata.copy()
        results['is_anomaly'] = (predictions == -1)
        results['anomaly_score'] = scores
        results['normalized_score'] = (scores - scores.min()) / (scores.max() - scores.min() + 1e-10)
        
        # Determinar si debe alertar según el umbral
        results['should_alert'] = results['normalized_score'] < self.alert_threshold
        
        # Asegurar que no haya duplicados
        results = results.drop_duplicates(subset=['rep_GLSourceID'])
        
        return results
    
    def detect(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detecta anomalías y retorna registros anómalos con información completa
        
        Args:
            df: DataFrame con datos preprocesados
        
        Returns:
            DataFrame con registros anómalos y sus detalles
        """
        # Predecir anomalías
        predictions = self.predict(df)
        
        # Filtrar solo anomalías que deben alertar
        anomalies = predictions[predictions['should_alert']].copy()
        
        if len(anomalies) == 0:
            return pd.DataFrame()
        
        # Obtener solo el ID y los scores de las predicciones, eliminando duplicados
        anomaly_ids = anomalies[['rep_GLSourceID', 'is_anomaly', 'anomaly_score', 'normalized_score']].copy()
        anomaly_ids = anomaly_ids.drop_duplicates(subset=['rep_GLSourceID'])
        
        # Asegurar que df también tenga rep_GLSourceID único
        df_unique = df.drop_duplicates(subset=['rep_GLSourceID'])
        
        # Merge con datos originales para obtener toda la información
        anomaly_details = anomaly_ids.merge(
            df_unique,
            on='rep_GLSourceID',
            how='left'
        )
        
        # Seleccionar columnas relevantes para el tracking
        tracking_fields = self.config['detection']['tracking_fields']
        available_fields = [f for f in tracking_fields if f in anomaly_details.columns]
        
        # Asegurar que no haya columnas duplicadas y agregar scores
        result_cols = list(dict.fromkeys(available_fields + ['is_anomaly', 'anomaly_score', 'normalized_score']))
        result = anomaly_details[result_cols].copy()
        
        # Agregar información adicional útil si existe
        if 'monthly_mean' in anomaly_details.columns and 'monthly_mean' not in result_cols:
            result['monthly_mean'] = anomaly_details['monthly_mean']
        if 'deviation_percentage' in anomaly_details.columns and 'deviation_percentage' not in result_cols:
            result['deviation_percentage'] = anomaly_details['deviation_percentage']
        
        return result
    
    def save_model(self, model_path: str = "models/anomaly_detector.pkl"):
        """
        Guarda el modelo entrenado
        
        Args:
            model_path: Ruta donde guardar el modelo
        """
        if self.model is None:
            raise ValueError("No hay modelo para guardar")
        
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'config': self.config
        }
        
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"💾 Modelo guardado en: {model_path}")
    
    def load_model(self, model_path: str = "models/anomaly_detector.pkl"):
        """
        Carga un modelo previamente entrenado
        
        Args:
            model_path: Ruta al modelo guardado
        """
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_columns = model_data['feature_columns']
        
        print(f"✅ Modelo cargado desde: {model_path}")
    
    def set_alert_threshold(self, threshold: float):
        """
        Establece un nuevo umbral de alerta
        
        Args:
            threshold: Nuevo umbral (0-1, valores más bajos = más sensible)
        """
        if not 0 <= threshold <= 1:
            raise ValueError("El umbral debe estar entre 0 y 1")
        
        self.alert_threshold = threshold
        print(f"🎛️  Umbral de alerta actualizado a: {threshold}")

