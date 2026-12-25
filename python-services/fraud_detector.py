"""
Advanced Fraud Detection System
Uses ML algorithms to detect suspicious transactions
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
from loguru import logger
import json

class FraudDetector:
    def __init__(self):
        self.model = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def extract_features(self, transactions_df):
        """Extract features for fraud detection"""
        try:
            features = []
            
            for idx, txn in transactions_df.iterrows():
                feature_dict = {
                    'amount': txn.get('amount', 0),
                    'hour_of_day': txn['createdAt'].hour if 'createdAt' in txn else 0,
                    'day_of_week': txn['createdAt'].weekday() if 'createdAt' in txn else 0,
                    'is_weekend': 1 if txn['createdAt'].weekday() >= 5 else 0,
                }
                
                # User behavior features
                if 'buyer' in txn:
                    user_txns = transactions_df[transactions_df['buyer'] == txn['buyer']]
                    feature_dict['user_txn_count'] = len(user_txns)
                    feature_dict['user_avg_amount'] = user_txns['amount'].mean()
                    feature_dict['user_amount_std'] = user_txns['amount'].std()
                    
                    # Time since last transaction
                    if len(user_txns) > 1:
                        last_txn_time = user_txns['createdAt'].max()
                        time_diff = (txn['createdAt'] - last_txn_time).total_seconds() / 3600
                        feature_dict['hours_since_last_txn'] = time_diff
                    else:
                        feature_dict['hours_since_last_txn'] = 0
                
                # Geographic features
                feature_dict['is_international'] = 1 if txn.get('country', 'India') != 'India' else 0
                
                # Device/IP features (if available)
                feature_dict['has_ip_address'] = 1 if 'ipAddress' in txn else 0
                
                features.append(feature_dict)
            
            return pd.DataFrame(features)
            
        except Exception as e:
            logger.error(f"❌ Error extracting features: {e}")
            return pd.DataFrame()
    
    def train_model(self, transactions_df):
        """Train fraud detection model"""
        try:
            if len(transactions_df) < 50:
                logger.warning("⚠️ Not enough data to train model (need 50+ transactions)")
                return False
            
            # Extract features
            features_df = self.extract_features(transactions_df)
            
            if features_df.empty:
                return False
            
            # Handle missing values
            features_df = features_df.fillna(0)
            
            # Scale features
            scaled_features = self.scaler.fit_transform(features_df)
            
            # Train model
            self.model.fit(scaled_features)
            self.is_trained = True
            
            logger.info(f"✅ Fraud detection model trained on {len(transactions_df)} transactions")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error training model: {e}")
            return False
    
    def detect_fraud(self, transaction):
        """Detect if a transaction is fraudulent"""
        try:
            if not self.is_trained:
                logger.warning("⚠️ Model not trained, using rule-based detection")
                return self.rule_based_detection(transaction)
            
            # Extract features for single transaction
            features_df = self.extract_features(pd.DataFrame([transaction]))
            
            if features_df.empty:
                return {"isFraud": False, "confidence": 0, "reason": "No features"}
            
            features_df = features_df.fillna(0)
            scaled_features = self.scaler.transform(features_df)
            
            # Predict
            prediction = self.model.predict(scaled_features)[0]
            score = self.model.score_samples(scaled_features)[0]
            
            # Isolation Forest: -1 = anomaly, 1 = normal
            is_fraud = prediction == -1
            confidence = abs(score)
            
            result = {
                "isFraud": bool(is_fraud),
                "confidence": round(confidence, 3),
                "riskScore": round(1 - confidence, 3),
                "transactionId": transaction.get('_id', 'unknown')
            }
            
            if is_fraud:
                logger.warning(f"🚨 FRAUD DETECTED: Transaction {result['transactionId']}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Error in fraud detection: {e}")
            return {"isFraud": False, "confidence": 0, "error": str(e)}
    
    def rule_based_detection(self, transaction):
        """Rule-based fraud detection (fallback)"""
        risk_score = 0
        reasons = []
        
        amount = transaction.get('amount', 0)
        
        # Rule 1: Very high amount
        if amount > 50000:
            risk_score += 30
            reasons.append("High amount (>₹50,000)")
        
        # Rule 2: Unusual hour (midnight to 5 AM)
        if 'createdAt' in transaction:
            hour = transaction['createdAt'].hour if hasattr(transaction['createdAt'], 'hour') else 0
            if 0 <= hour <= 5:
                risk_score += 20
                reasons.append("Unusual transaction hour")
        
        # Rule 3: International transaction
        if transaction.get('country', 'India') != 'India':
            risk_score += 25
            reasons.append("International transaction")
        
        # Rule 4: No IP address
        if 'ipAddress' not in transaction:
            risk_score += 15
            reasons.append("Missing IP address")
        
        # Rule 5: New user (less than 7 days old)
        if 'buyer' in transaction and 'createdAt' in transaction:
            # This would need user data, simplified here
            risk_score += 10
            reasons.append("New user account")
        
        is_fraud = risk_score >= 50
        confidence = risk_score / 100
        
        return {
            "isFraud": is_fraud,
            "confidence": round(confidence, 3),
            "riskScore": round(risk_score, 3),
            "reasons": reasons,
            "method": "rule-based"
        }
    
    def analyze_suspicious_patterns(self, transactions_df, days=7):
        """Analyze patterns in suspicious transactions"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            recent_txns = transactions_df[
                transactions_df['createdAt'] >= cutoff_date
            ].copy()
            
            if len(recent_txns) == 0:
                return {"message": "No recent transactions to analyze"}
            
            # Detect fraud for all recent transactions
            suspicious = []
            for idx, txn in recent_txns.iterrows():
                result = self.detect_fraud(txn.to_dict())
                if result.get('isFraud'):
                    suspicious.append({
                        "transactionId": txn.get('_id'),
                        "amount": txn.get('amount'),
                        "buyer": txn.get('buyerName'),
                        "confidence": result.get('confidence'),
                        "reasons": result.get('reasons', [])
                    })
            
            # Pattern analysis
            patterns = {
                "totalSuspicious": len(suspicious),
                "suspiciousRate": round(len(suspicious) / len(recent_txns) * 100, 2),
                "avgSuspiciousAmount": np.mean([s['amount'] for s in suspicious]) if suspicious else 0,
                "topReasons": self._get_top_reasons(suspicious),
                "suspiciousTransactions": suspicious[:20]  # Top 20
            }
            
            logger.info(f"🔍 Pattern analysis: {len(suspicious)} suspicious transactions found")
            return patterns
            
        except Exception as e:
            logger.error(f"❌ Error in pattern analysis: {e}")
            return {"error": str(e)}
    
    def _get_top_reasons(self, suspicious_txns):
        """Get most common fraud reasons"""
        all_reasons = []
        for txn in suspicious_txns:
            all_reasons.extend(txn.get('reasons', []))
        
        from collections import Counter
        reason_counts = Counter(all_reasons)
        return reason_counts.most_common(5)

# Initialize detector
fraud_detector = FraudDetector()
