"""
Security Analysis System
Monitors for security threats and vulnerabilities
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from loguru import logger
import hashlib
import re

class SecurityAnalyzer:
    def __init__(self):
        self.suspicious_patterns = []
        self.blocked_ips = set()
        self.failed_login_attempts = {}
        
    def analyze_login_attempt(self, email, ip_address, user_agent, success=False):
        """Analyze login attempt for security threats"""
        try:
            threat_level = 0
            threats = []
            
            # Check for brute force
            if email in self.failed_login_attempts:
                attempts = self.failed_login_attempts[email]
                recent_attempts = [a for a in attempts if 
                                 (datetime.now() - a['timestamp']).seconds < 300]  # Last 5 minutes
                
                if len(recent_attempts) >= 5:
                    threat_level += 50
                    threats.append("Brute force attack detected")
                    self.blocked_ips.add(ip_address)
            
            # Check for suspicious IP patterns
            if self._is_suspicious_ip(ip_address):
                threat_level += 30
                threats.append("Suspicious IP address")
            
            # Check for bot-like user agent
            if self._is_bot_user_agent(user_agent):
                threat_level += 20
                threats.append("Bot-like user agent detected")
            
            # Record attempt
            if not success:
                if email not in self.failed_login_attempts:
                    self.failed_login_attempts[email] = []
                self.failed_login_attempts[email].append({
                    'timestamp': datetime.now(),
                    'ip': ip_address,
                    'user_agent': user_agent
                })
            
            result = {
                "threatLevel": threat_level,
                "threats": threats,
                "isBlocked": ip_address in self.blocked_ips,
                "email": email,
                "ip": ip_address,
                "timestamp": datetime.now().isoformat()
            }
            
            if threat_level >= 50:
                logger.warning(f"🚨 SECURITY THREAT: {threats} from {ip_address}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Error in login analysis: {e}")
            return {"threatLevel": 0, "threats": [], "error": str(e)}
    
    def _is_suspicious_ip(self, ip_address):
        """Check if IP is suspicious"""
        if not ip_address:
            return True
        
        # Check for known malicious IP ranges (simplified)
        suspicious_ranges = [
            '192.168.',  # Private IPs (shouldn't be used in production)
            '10.',       # Private IPs
            '172.16.',   # Private IPs
        ]
        
        for range_prefix in suspicious_ranges:
            if ip_address.startswith(range_prefix):
                return True
        
        # Check if IP is in blocked list
        if ip_address in self.blocked_ips:
            return True
        
        return False
    
    def _is_bot_user_agent(self, user_agent):
        """Detect bot-like user agents"""
        if not user_agent:
            return True
        
        bot_indicators = [
            'bot', 'crawler', 'spider', 'scraper',
            'python-requests', 'curl', 'wget',
            'headless', 'phantom', 'selenium'
        ]
        
        user_agent_lower = user_agent.lower()
        for indicator in bot_indicators:
            if indicator in user_agent_lower:
                return True
        
        return False
    
    def analyze_transaction_security(self, transaction):
        """Analyze transaction for security issues"""
        try:
            security_issues = []
            risk_score = 0
            
            # Check for missing security fields
            required_fields = ['ipAddress', 'userAgent', 'buyerEmail']
            for field in required_fields:
                if field not in transaction or not transaction[field]:
                    security_issues.append(f"Missing {field}")
                    risk_score += 10
            
            # Check for suspicious amount patterns
            amount = transaction.get('amount', 0)
            if amount > 100000:  # Very high amount
                security_issues.append("Unusually high transaction amount")
                risk_score += 25
            
            # Check for rapid successive transactions
            if 'buyer' in transaction:
                buyer_txns = self._get_recent_buyer_transactions(transaction['buyer'])
                if len(buyer_txns) > 10:  # More than 10 transactions in short time
                    security_issues.append("Rapid successive transactions")
                    risk_score += 30
            
            # Check for email validation
            email = transaction.get('buyerEmail', '')
            if not self._is_valid_email(email):
                security_issues.append("Invalid email format")
                risk_score += 15
            
            result = {
                "isSecure": risk_score < 50,
                "riskScore": risk_score,
                "securityIssues": security_issues,
                "transactionId": transaction.get('_id'),
                "recommendation": self._get_security_recommendation(risk_score)
            }
            
            if risk_score >= 50:
                logger.warning(f"🔒 SECURITY ISSUE: Transaction {transaction.get('_id')} - Risk Score: {risk_score}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Error in transaction security analysis: {e}")
            return {"isSecure": False, "riskScore": 100, "error": str(e)}
    
    def _is_valid_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def _get_recent_buyer_transactions(self, buyer_id, hours=1):
        """Get recent transactions for a buyer (simplified)"""
        # In real implementation, this would query MongoDB
        return []
    
    def _get_security_recommendation(self, risk_score):
        """Get security recommendation based on risk score"""
        if risk_score < 30:
            return "Low risk - No action needed"
        elif risk_score < 50:
            return "Medium risk - Monitor closely"
        elif risk_score < 75:
            return "High risk - Require additional verification"
        else:
            return "Critical risk - Block transaction"
    
    def generate_security_report(self, days=7):
        """Generate comprehensive security report"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            report = {
                "period": f"Last {days} days",
                "generatedAt": datetime.now().isoformat(),
                "blockedIPs": len(self.blocked_ips),
                "failedLoginAttempts": sum(len(attempts) for attempts in self.failed_login_attempts.values()),
                "suspiciousPatterns": len(self.suspicious_patterns),
                "topThreats": self._get_top_threats(),
                "recommendations": self._get_security_recommendations()
            }
            
            logger.info(f"🔐 Security report generated for last {days} days")
            return report
            
        except Exception as e:
            logger.error(f"❌ Error generating security report: {e}")
            return {"error": str(e)}
    
    def _get_top_threats(self):
        """Get most common security threats"""
        # Simplified - in real implementation, aggregate from logs
        return [
            {"threat": "Brute force attempts", "count": 15},
            {"threat": "Suspicious IPs", "count": 8},
            {"threat": "Bot traffic", "count": 12}
        ]
    
    def _get_security_recommendations(self):
        """Get security recommendations"""
        return [
            "Enable 2FA for all admin accounts",
            "Implement IP whitelisting for sensitive operations",
            "Add CAPTCHA for login attempts",
            "Regular security audits recommended",
            "Monitor failed login attempts closely"
        ]
    
    def hash_sensitive_data(self, data):
        """Hash sensitive data for secure storage"""
        if isinstance(data, str):
            return hashlib.sha256(data.encode()).hexdigest()
        return data

# Initialize analyzer
security_analyzer = SecurityAnalyzer()
