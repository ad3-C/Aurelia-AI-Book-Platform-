"""
Advanced Analytics Engine using Pandas
Handles revenue analysis, user behavior, and predictive insights
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from loguru import logger
import json

class AnalyticsEngine:
    def __init__(self):
        self.transactions_df = None
        self.users_df = None
        self.books_df = None
        
    def load_data(self, transactions, users, books):
        """Load data from MongoDB into Pandas DataFrames"""
        try:
            self.transactions_df = pd.DataFrame(transactions)
            self.users_df = pd.DataFrame(users)
            self.books_df = pd.DataFrame(books)
            
            # Convert timestamps
            if 'createdAt' in self.transactions_df.columns:
                self.transactions_df['createdAt'] = pd.to_datetime(self.transactions_df['createdAt'])
            
            logger.info("✅ Data loaded successfully into Analytics Engine")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error loading data: {e}")
            return False
    
    def get_revenue_analytics(self, days=30):
        """Generate comprehensive revenue analytics"""
        try:
            if self.transactions_df is None or self.transactions_df.empty:
                return {"error": "No transaction data available"}
            
            # Filter for last N days
            cutoff_date = datetime.now() - timedelta(days=days)
            recent_txns = self.transactions_df[
                self.transactions_df['createdAt'] >= cutoff_date
            ].copy()
            
            # Basic metrics
            total_revenue = recent_txns['amount'].sum()
            total_transactions = len(recent_txns)
            avg_order_value = recent_txns['amount'].mean() if total_transactions > 0 else 0
            
            # Revenue by book
            revenue_by_book = recent_txns.groupby('bookTitle').agg({
                'amount': ['sum', 'count', 'mean']
            }).reset_index()
            revenue_by_book.columns = ['bookTitle', 'totalRevenue', 'salesCount', 'avgPrice']
            revenue_by_book = revenue_by_book.sort_values('totalRevenue', ascending=False)
            
            # Revenue by day (trend)
            recent_txns['date'] = recent_txns['createdAt'].dt.date
            daily_revenue = recent_txns.groupby('date')['amount'].sum().reset_index()
            
            # Top performing books
            top_books = revenue_by_book.head(5).to_dict('records')
            
            # Growth calculation
            if len(daily_revenue) >= 7:
                last_week = daily_revenue.tail(7)['amount'].sum()
                prev_week = daily_revenue.tail(14).head(7)['amount'].sum()
                growth_rate = ((last_week - prev_week) / prev_week * 100) if prev_week > 0 else 0
            else:
                growth_rate = 0
            
            analytics = {
                "period": f"Last {days} days",
                "totalRevenue": round(total_revenue, 2),
                "totalTransactions": int(total_transactions),
                "averageOrderValue": round(avg_order_value, 2),
                "growthRate": round(growth_rate, 2),
                "topBooks": top_books,
                "dailyRevenue": daily_revenue.to_dict('records'),
                "revenueByBook": revenue_by_book.to_dict('records')
            }
            
            logger.info(f"📊 Revenue analytics generated: ₹{total_revenue:.2f}")
            return analytics
            
        except Exception as e:
            logger.error(f"❌ Error in revenue analytics: {e}")
            return {"error": str(e)}
    
    def get_user_behavior_analytics(self):
        """Analyze user behavior patterns"""
        try:
            if self.users_df is None or self.users_df.empty:
                return {"error": "No user data available"}
            
            # User registration trends
            self.users_df['createdAt'] = pd.to_datetime(self.users_df['createdAt'])
            self.users_df['registrationDate'] = self.users_df['createdAt'].dt.date
            
            registration_trends = self.users_df.groupby('registrationDate').size().reset_index()
            registration_trends.columns = ['date', 'newUsers']
            
            # Active users (logged in in last 7 days)
            seven_days_ago = datetime.now() - timedelta(days=7)
            active_users = self.users_df[
                self.users_df['lastLogin'] >= seven_days_ago
            ].shape[0]
            
            # User engagement metrics
            total_users = len(self.users_df)
            engagement_rate = (active_users / total_users * 100) if total_users > 0 else 0
            
            # Top users by balance
            top_users = self.users_df.nlargest(10, 'balance')[['name', 'email', 'balance']].to_dict('records')
            
            analytics = {
                "totalUsers": total_users,
                "activeUsers": active_users,
                "engagementRate": round(engagement_rate, 2),
                "registrationTrends": registration_trends.to_dict('records'),
                "topUsers": top_users
            }
            
            logger.info(f"👥 User behavior analytics: {total_users} total, {active_users} active")
            return analytics
            
        except Exception as e:
            logger.error(f"❌ Error in user analytics: {e}")
            return {"error": str(e)}
    
    def predict_revenue(self, days_ahead=30):
        """Predict future revenue using simple moving average"""
        try:
            if self.transactions_df is None or self.transactions_df.empty:
                return {"error": "Insufficient data for prediction"}
            
            # Get last 90 days of data
            cutoff_date = datetime.now() - timedelta(days=90)
            historical = self.transactions_df[
                self.transactions_df['createdAt'] >= cutoff_date
            ].copy()
            
            if len(historical) < 30:
                return {"error": "Need at least 30 days of data for prediction"}
            
            # Daily revenue
            historical['date'] = historical['createdAt'].dt.date
            daily = historical.groupby('date')['amount'].sum().reset_index()
            daily = daily.sort_values('date')
            
            # Simple moving average (7-day)
            daily['moving_avg'] = daily['amount'].rolling(window=7).mean()
            
            # Predict next N days
            last_avg = daily['moving_avg'].iloc[-1]
            predictions = []
            
            for i in range(1, days_ahead + 1):
                pred_date = datetime.now() + timedelta(days=i)
                predictions.append({
                    "date": pred_date.strftime('%Y-%m-%d'),
                    "predictedRevenue": round(last_avg, 2),
                    "confidence": 0.7  # Simple confidence metric
                })
            
            prediction = {
                "period": f"Next {days_ahead} days",
                "totalPredictedRevenue": round(last_avg * days_ahead, 2),
                "dailyAverage": round(last_avg, 2),
                "predictions": predictions,
                "methodology": "7-day Moving Average"
            }
            
            logger.info(f"🔮 Revenue prediction: ₹{last_avg * days_ahead:.2f} for next {days_ahead} days")
            return prediction
            
        except Exception as e:
            logger.error(f"❌ Error in revenue prediction: {e}")
            return {"error": str(e)}
    
    def get_book_performance_metrics(self):
        """Detailed book performance analysis"""
        try:
            if self.transactions_df is None or self.books_df is None:
                return {"error": "Insufficient data"}
            
            # Merge transactions with books
            merged = self.transactions_df.merge(
                self.books_df, 
                left_on='bookId', 
                right_on='_id', 
                how='left'
            )
            
            # Performance metrics per book
            performance = merged.groupby('title').agg({
                'amount': ['sum', 'count', 'mean', 'std'],
                'rating': 'mean'
            }).reset_index()
            
            performance.columns = ['title', 'totalRevenue', 'salesCount', 'avgPrice', 'priceStd', 'avgRating']
            
            # Calculate conversion rate (impressions to sales)
            if 'impressions' in self.books_df.columns:
                book_impressions = self.books_df.set_index('_id')['impressions']
                performance['impressions'] = performance['title'].map(
                    merged.groupby('title').size()
                )
                performance['conversionRate'] = (
                    performance['salesCount'] / performance['impressions'] * 100
                ).fillna(0)
            
            # Sort by revenue
            performance = performance.sort_values('totalRevenue', ascending=False)
            
            metrics = {
                "bookPerformance": performance.to_dict('records'),
                "totalBooks": len(performance),
                "topPerformingBook": performance.iloc[0]['title'] if len(performance) > 0 else None,
                "averageRevenuePerBook": round(performance['totalRevenue'].mean(), 2)
            }
            
            logger.info(f"📚 Book performance analyzed: {len(performance)} books")
            return metrics
            
        except Exception as e:
            logger.error(f"❌ Error in book performance: {e}")
            return {"error": str(e)}
    
    def export_report(self, report_type='full'):
        """Export analytics report as JSON or CSV"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            if report_type == 'revenue':
                data = self.get_revenue_analytics()
                filename = f"revenue_report_{timestamp}.json"
                
            elif report_type == 'users':
                data = self.get_user_behavior_analytics()
                filename = f"user_report_{timestamp}.json"
                
            elif report_type == 'predictions':
                data = self.predict_revenue()
                filename = f"prediction_report_{timestamp}.json"
                
            else:  # Full report
                data = {
                    "generatedAt": datetime.now().isoformat(),
                    "revenue": self.get_revenue_analytics(),
                    "users": self.get_user_behavior_analytics(),
                    "predictions": self.predict_revenue(),
                    "books": self.get_book_performance_metrics()
                }
                filename = f"full_report_{timestamp}.json"
            
            # Save to file
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.info(f"📄 Report exported: {filename}")
            return {"success": True, "filename": filename, "data": data}
            
        except Exception as e:
            logger.error(f"❌ Error exporting report: {e}")
            return {"error": str(e)}

# Initialize engine
analytics_engine = AnalyticsEngine()
