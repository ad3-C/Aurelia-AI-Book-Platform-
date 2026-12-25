"""
Python API Server
Exposes analytics and security services to Node.js backend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import services
from analytics_engine import analytics_engine
from fraud_detector import fraud_detector
from security_analyzer import security_analyzer

app = Flask(__name__)
CORS(app)

# MongoDB connection
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/aurelia')
client = MongoClient(MONGODB_URI)
db = client.get_default_database()

# ============================================
# ANALYTICS ENDPOINTS
# ============================================

@app.route('/api/analytics/revenue', methods=['GET'])
def get_revenue_analytics():
    """Get revenue analytics"""
    try:
        days = int(request.args.get('days', 30))
        
        # Load data from MongoDB
        transactions = list(db.transactions.find())
        users = list(db.users.find())
        books = list(db.books.find())
        
        # Load into analytics engine
        analytics_engine.load_data(transactions, users, books)
        
        # Get analytics
        analytics = analytics_engine.get_revenue_analytics(days)
        
        return jsonify({"success": True, "data": analytics})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/analytics/users', methods=['GET'])
def get_user_analytics():
    """Get user behavior analytics"""
    try:
        users = list(db.users.find())
        transactions = list(db.transactions.find())
        books = list(db.books.find())
        
        analytics_engine.load_data(transactions, users, books)
        analytics = analytics_engine.get_user_behavior_analytics()
        
        return jsonify({"success": True, "data": analytics})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/analytics/predictions', methods=['GET'])
def get_predictions():
    """Get revenue predictions"""
    try:
        days = int(request.args.get('days', 30))
        
        transactions = list(db.transactions.find())
        users = list(db.users.find())
        books = list(db.books.find())
        
        analytics_engine.load_data(transactions, users, books)
        predictions = analytics_engine.predict_revenue(days)
        
        return jsonify({"success": True, "data": predictions})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/analytics/books', methods=['GET'])
def get_book_analytics():
    """Get book performance analytics"""
    try:
        transactions = list(db.transactions.find())
        books = list(db.books.find())
        
        analytics_engine.load_data(transactions, [], books)
        metrics = analytics_engine.get_book_performance_metrics()
        
        return jsonify({"success": True, "data": metrics})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/analytics/export', methods=['GET'])
def export_report():
    """Export analytics report"""
    try:
        report_type = request.args.get('type', 'full')
        
        transactions = list(db.transactions.find())
        users = list(db.users.find())
        books = list(db.books.find())
        
        analytics_engine.load_data(transactions, users, books)
        report = analytics_engine.export_report(report_type)
        
        return jsonify(report)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================
# FRAUD DETECTION ENDPOINTS
# ============================================

@app.route('/api/security/check-transaction', methods=['POST'])
def check_transaction_fraud():
    """Check if transaction is fraudulent"""
    try:
        transaction = request.json
        
        # Load recent transactions for training
        recent_txns = list(db.transactions.find().limit(1000))
        
        if len(recent_txns) >= 50 and not fraud_detector.is_trained:
            fraud_detector.train_model(pd.DataFrame(recent_txns))
        
        # Detect fraud
        result = fraud_detector.detect_fraud(transaction)
        
        return jsonify({"success": True, "data": result})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/security/patterns', methods=['GET'])
def analyze_patterns():
    """Analyze suspicious patterns"""
    try:
        days = int(request.args.get('days', 7))
        
        transactions = list(db.transactions.find())
        transactions_df = pd.DataFrame(transactions)
        
        if not transactions_df.empty:
            transactions_df['createdAt'] = pd.to_datetime(transactions_df['createdAt'])
        
        patterns = fraud_detector.analyze_suspicious_patterns(transactions_df, days)
        
        return jsonify({"success": True, "data": patterns})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================
# SECURITY ENDPOINTS
# ============================================

@app.route('/api/security/analyze-login', methods=['POST'])
def analyze_login():
    """Analyze login attempt for security"""
    try:
        data = request.json
        email = data.get('email')
        ip_address = data.get('ip')
        user_agent = data.get('userAgent')
        success = data.get('success', False)
        
        result = security_analyzer.analyze_login_attempt(
            email, ip_address, user_agent, success
        )
        
        return jsonify({"success": True, "data": result})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/security/check-transaction', methods=['POST'])
def check_transaction_security():
    """Check transaction security"""
    try:
        transaction = request.json
        result = security_analyzer.analyze_transaction_security(transaction)
        
        return jsonify({"success": True, "data": result})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/security/report', methods=['GET'])
def get_security_report():
    """Get security report"""
    try:
        days = int(request.args.get('days', 7))
        report = security_analyzer.generate_security_report(days)
        
        return jsonify({"success": True, "data": report})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================
# HEALTH CHECK
# ============================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "python-analytics",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

# ============================================
# START SERVER
# ============================================

if __name__ == '__main__':
    port = int(os.getenv('PYTHON_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    logger.info(f"🚀 Python Analytics Server starting on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
