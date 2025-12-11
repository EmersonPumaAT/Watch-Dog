"""
Módulo de preprocesamiento y análisis de patrones mensuales
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime


class DataPreprocessor:
    """Clase para preprocesar datos y calcular estadísticas mensuales"""
    
    def __init__(self, date_column: str = "dtmDate"):
        """
        Inicializa el preprocesador
        
        Args:
            date_column: Nombre de la columna de fecha
        """
        self.date_column = date_column
    
    def preprocess(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Preprocesa los datos básicos
        
        Args:
            df: DataFrame con los datos crudos
        
        Returns:
            DataFrame preprocesado
        """
        df = df.copy()
        
        # Asegurar que la fecha sea datetime
        if self.date_column in df.columns:
            df[self.date_column] = pd.to_datetime(df[self.date_column])
            df['year'] = df[self.date_column].dt.year
            df['month'] = df[self.date_column].dt.month
            df['year_month'] = df[self.date_column].dt.to_period('M')
        
        # Calcular monto total (crédito - débito)
        if 'curCredit' in df.columns and 'curDebit' in df.columns:
            df['curCredit'] = pd.to_numeric(df['curCredit'], errors='coerce').fillna(0)
            df['curDebit'] = pd.to_numeric(df['curDebit'], errors='coerce').fillna(0)
            df['amount'] = df['curCredit'] - df['curDebit']
            df['abs_amount'] = df['amount'].abs()
        
        return df
    
    def calculate_monthly_stats(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula estadísticas mensuales por cuenta/oficina
        
        Args:
            df: DataFrame preprocesado
        
        Returns:
            DataFrame con estadísticas mensuales
        """
        if 'year_month' not in df.columns:
            df = self.preprocess(df)
        
        # Agrupar por mes y calcular estadísticas
        monthly_stats = df.groupby('year_month').agg({
            'abs_amount': ['mean', 'median', 'std', 'min', 'max', 'count'],
            'curCredit': 'sum',
            'curDebit': 'sum',
            'accountID': 'nunique',
            'officeId': 'nunique'
        }).reset_index()
        
        # Aplanar nombres de columnas
        monthly_stats.columns = [
            'year_month',
            'monthly_mean',
            'monthly_median',
            'monthly_std',
            'monthly_min',
            'monthly_max',
            'transaction_count',
            'total_credit',
            'total_debit',
            'unique_accounts',
            'unique_offices'
        ]
        
        return monthly_stats
    
    def calculate_account_monthly_stats(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula estadísticas mensuales por cuenta
        
        Args:
            df: DataFrame preprocesado
        
        Returns:
            DataFrame con estadísticas mensuales por cuenta
        """
        if 'year_month' not in df.columns:
            df = self.preprocess(df)
        
        # Agrupar por cuenta y mes
        account_monthly = df.groupby(['accountID', 'year_month']).agg({
            'abs_amount': ['mean', 'median', 'std', 'min', 'max', 'count'],
            'curCredit': 'sum',
            'curDebit': 'sum'
        }).reset_index()
        
        # Aplanar nombres de columnas
        account_monthly.columns = [
            'accountID',
            'year_month',
            'account_monthly_mean',
            'account_monthly_median',
            'account_monthly_std',
            'account_monthly_min',
            'account_monthly_max',
            'account_transaction_count',
            'account_total_credit',
            'account_total_debit'
        ]
        
        return account_monthly
    
    def enrich_with_stats(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enriquece el DataFrame original con estadísticas mensuales
        
        Args:
            df: DataFrame preprocesado
        
        Returns:
            DataFrame enriquecido con estadísticas
        """
        df = self.preprocess(df)
        
        # Calcular estadísticas mensuales generales
        monthly_stats = self.calculate_monthly_stats(df)
        
        # Calcular estadísticas por cuenta
        account_monthly_stats = self.calculate_account_monthly_stats(df)
        
        # Merge con estadísticas mensuales generales
        df = df.merge(monthly_stats, on='year_month', how='left')
        
        # Merge con estadísticas por cuenta
        df = df.merge(account_monthly_stats, on=['accountID', 'year_month'], how='left')
        
        # Calcular desviación respecto al promedio mensual
        df['deviation_from_monthly_mean'] = (
            df['abs_amount'] - df['monthly_mean']
        )
        df['deviation_percentage'] = (
            (df['abs_amount'] - df['monthly_mean']) / df['monthly_mean'] * 100
        ).replace([np.inf, -np.inf], np.nan).fillna(0)
        
        # Calcular desviación respecto al promedio de la cuenta
        df['deviation_from_account_mean'] = (
            df['abs_amount'] - df['account_monthly_mean']
        )
        df['deviation_from_account_percentage'] = (
            (df['abs_amount'] - df['account_monthly_mean']) / 
            df['account_monthly_mean'] * 100
        ).replace([np.inf, -np.inf], np.nan).fillna(0)
        
        return df
    
    def prepare_features(self, df: pd.DataFrame, feature_columns: List[str]) -> pd.DataFrame:
        """
        Prepara las características para el modelo de detección
        
        Args:
            df: DataFrame enriquecido
            feature_columns: Lista de columnas a usar como características
        
        Returns:
            DataFrame con características preparadas
        """
        df = self.enrich_with_stats(df)
        
        # Seleccionar y limpiar características
        features_df = df[feature_columns + ['rep_GLSourceID']].copy()
        
        # Rellenar valores nulos
        for col in feature_columns:
            if features_df[col].dtype in ['int64', 'float64']:
                features_df[col] = features_df[col].fillna(0)
            else:
                features_df[col] = features_df[col].fillna('')
        
        return features_df

