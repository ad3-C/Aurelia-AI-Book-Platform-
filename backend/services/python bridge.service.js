/**
 * Python Bridge Service
 * Communicates with Python microservices
 */

const axios = require('axios');
const logger = require('../utils/logger');

const PYTHON_API_URL = process.env.PYTHON_API_URL || 'http://localhost:5000';

class PythonBridgeService {
    constructor() {
        this.client = axios.create({
            baseURL: PYTHON_API_URL,
            timeout: 30000,
            headers: {
                'Content-Type': 'application/json'
            }
        });
    }

    // ============================================
    // ANALYTICS METHODS
    // ============================================

    async getRevenueAnalytics(days = 30) {
        try {
            const response = await this.client.get(`/api/analytics/revenue?days=${days}`);
            return response.data;
        } catch (error) {
            logger.error('Error fetching revenue analytics:', error.message);
            throw error;
        }
    }

    async getUserAnalytics() {
        try {
            const response = await this.client.get('/api/analytics/users');
            return response.data;
        } catch (error) {
            logger.error('Error fetching user analytics:', error.message);
            throw error;
        }
    }

    async getPredictions(days = 30) {
        try {
            const response = await this.client.get(`/api/analytics/predictions?days=${days}`);
            return response.data;
        } catch (error) {
            logger.error('Error fetching predictions:', error.message);
            throw error;
        }
    }

    async getBookAnalytics() {
        try {
            const response = await this.client.get('/api/analytics/books');
            return response.data;
        } catch (error) {
            logger.error('Error fetching book analytics:', error.message);
            throw error;
        }
    }

    async exportReport(type = 'full') {
        try {
            const response = await this.client.get(`/api/analytics/export?type=${type}`);
            return response.data;
        } catch (error) {
            logger.error('Error exporting report:', error.message);
            throw error;
        }
    }

    // ============================================
    // FRAUD DETECTION METHODS
    // ============================================

    async checkTransactionFraud(transaction) {
        try {
            const response = await this.client.post('/api/security/check-transaction', transaction);
            return response.data;
        } catch (error) {
            logger.error('Error checking transaction fraud:', error.message);
            throw error;
        }
    }

    async analyzeSuspiciousPatterns(days = 7) {
        try {
            const response = await this.client.get(`/api/security/patterns?days=${days}`);
            return response.data;
        } catch (error) {
            logger.error('Error analyzing patterns:', error.message);
            throw error;
        }
    }

    // ============================================
    // SECURITY METHODS
    // ============================================

    async analyzeLoginAttempt(loginData) {
        try {
            const response = await this.client.post('/api/security/analyze-login', loginData);
            return response.data;
        } catch (error) {
            logger.error('Error analyzing login:', error.message);
            throw error;
        }
    }

    async checkTransactionSecurity(transaction) {
        try {
            const response = await this.client.post('/api/security/check-transaction', transaction);
            return response.data;
        } catch (error) {
            logger.error('Error checking transaction security:', error.message);
            throw error;
        }
    }

    async getSecurityReport(days = 7) {
        try {
            const response = await this.client.get(`/api/security/report?days=${days}`);
            return response.data;
        } catch (error) {
            logger.error('Error fetching security report:', error.message);
            throw error;
        }
    }

    // ============================================
    // HEALTH CHECK
    // ============================================

    async healthCheck() {
        try {
            const response = await this.client.get('/health');
            return response.data;
        } catch (error) {
            logger.error('Python service health check failed:', error.message);
            return { status: 'unhealthy', error: error.message };
        }
    }
}

module.exports = new PythonBridgeService();
