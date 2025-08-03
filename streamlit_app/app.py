"""
Streamlit Application for QuantumFinance Credit Score API
Provides a user-friendly interface for credit score predictions.
"""

import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
from typing import Dict, Any, List
import time

# Page configuration
st.set_page_config(
    page_title="QuantumFinance Credit Score",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .prediction-card {
        background-color: #e8f4f8;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 2px solid #4ECDC4;
    }
    .error-card {
        background-color: #ffe6e6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff6b6b;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"

class CreditScoreApp:
    """Main application class for the Streamlit credit score interface."""
    
    def __init__(self):
        """Initialize the application."""
        self.session_state = st.session_state
        self.setup_session_state()
    
    def setup_session_state(self):
        """Setup session state variables."""
        if 'authenticated' not in self.session_state:
            self.session_state.authenticated = False
        if 'token' not in self.session_state:
            self.session_state.token = None
        if 'username' not in self.session_state:
            self.session_state.username = None
        if 'predictions_history' not in self.session_state:
            self.session_state.predictions_history = []
    
    def login(self, username: str, password: str) -> bool:
        """Authenticate user with the API."""
        try:
            response = requests.post(
                f"{API_BASE_URL}/auth/login",
                json={"username": username, "password": password},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.session_state.token = data['access_token']
                self.session_state.username = username
                self.session_state.authenticated = True
                return True
            else:
                st.error(f"Login failed: {response.json().get('detail', 'Unknown error')}")
                return False
                
        except requests.exceptions.RequestException as e:
            st.error(f"Connection error: {str(e)}")
            return False
    
    def logout(self):
        """Logout user."""
        self.session_state.authenticated = False
        self.session_state.token = None
        self.session_state.username = None
    
    def get_headers(self) -> Dict[str, str]:
        """Get headers for API requests."""
        return {
            "Authorization": f"Bearer {self.session_state.token}",
            "Content-Type": "application/json"
        }
    
    def check_api_health(self) -> bool:
        """Check if the API is healthy."""
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information from API."""
        try:
            response = requests.get(
                f"{API_BASE_URL}/model/info",
                headers=self.get_headers(),
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {}
                
        except requests.exceptions.RequestException:
            return {}
    
    def predict_credit_score(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Make a credit score prediction."""
        try:
            response = requests.post(
                f"{API_BASE_URL}/predict",
                json=data,
                headers=self.get_headers(),
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                # Add to history
                self.session_state.predictions_history.append({
                    'timestamp': datetime.now().isoformat(),
                    'input': data,
                    'prediction': result
                })
                return result
            else:
                error_msg = response.json().get('detail', 'Unknown error')
                st.error(f"Prediction failed: {error_msg}")
                return {}
                
        except requests.exceptions.RequestException as e:
            st.error(f"Connection error: {str(e)}")
            return {}
    
    def render_login_page(self):
        """Render the login page."""
        st.markdown('<h1 class="main-header">🏦 QuantumFinance Credit Score</h1>', unsafe_allow_html=True)
        
        # Check API health
        if not self.check_api_health():
            st.error("⚠️ API is not available. Please ensure the API server is running.")
            st.info("To start the API server, run: `uvicorn src.api.main:app --host 0.0.0.0 --port 8000`")
            return
        
        st.success("✅ API is healthy and ready!")
        
        # Login form
        with st.form("login_form"):
            st.subheader("🔐 Login")
            
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            
            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                submit_button = st.form_submit_button("Login")
            
            if submit_button:
                if username and password:
                    if self.login(username, password):
                        st.success("Login successful!")
                        st.rerun()
                else:
                    st.error("Please enter both username and password.")
        
        # Demo credentials
        with st.expander("📋 Demo Credentials"):
            st.markdown("""
            **Admin User:**
            - Username: `admin`
            - Password: `admin123`
            
            **Partner Users:**
            - Username: `partner1` / Password: `partner123`
            - Username: `partner2` / Password: `partner456`
            """)
    
    def render_dashboard(self):
        """Render the main dashboard."""
        # Header
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.markdown('<h1 class="main-header">🏦 QuantumFinance Credit Score</h1>', unsafe_allow_html=True)
        
        with col2:
            st.metric("User", self.session_state.username)
        
        with col3:
            if st.button("🚪 Logout"):
                self.logout()
                st.rerun()
        
        # Model information
        model_info = self.get_model_info()
        if model_info:
            st.info(f"📊 Model Version: {model_info.get('model_version', 'Unknown')}")
        
        # Navigation
        tab1, tab2, tab3, tab4 = st.tabs(["🎯 Single Prediction", "📊 Batch Prediction", "📈 History", "ℹ️ About"])
        
        with tab1:
            self.render_single_prediction()
        
        with tab2:
            self.render_batch_prediction()
        
        with tab3:
            self.render_prediction_history()
        
        with tab4:
            self.render_about_page()
    
    def render_single_prediction(self):
        """Render single prediction form."""
        st.subheader("🎯 Single Credit Score Prediction")
        
        with st.form("prediction_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### Personal Information")
                age = st.number_input("Age", min_value=18, max_value=100, value=30)
                occupation = st.selectbox("Occupation", [
                    "Scientist", "Teacher", "Engineer", "Doctor", "Lawyer",
                    "Manager", "Accountant", "Sales", "Other"
                ])
                annual_income = st.number_input("Annual Income", min_value=0.0, value=50000.0)
                monthly_salary = st.number_input("Monthly In-hand Salary", min_value=0.0, value=4000.0)
                
                st.markdown("### Banking Information")
                num_bank_accounts = st.number_input("Number of Bank Accounts", min_value=0, value=2)
                num_credit_cards = st.number_input("Number of Credit Cards", min_value=0, value=2)
                interest_rate = st.slider("Interest Rate (%)", min_value=0.0, max_value=100.0, value=15.0)
            
            with col2:
                st.markdown("### Credit History")
                num_loans = st.number_input("Number of Loans", min_value=0, value=1)
                delay_from_due = st.number_input("Delay from Due Date (days)", min_value=0, value=0)
                num_delayed_payments = st.number_input("Number of Delayed Payments", min_value=0, value=0)
                changed_credit_limit = st.number_input("Changed Credit Limit", value=0.0)
                
                st.markdown("### Financial Metrics")
                num_credit_inquiries = st.number_input("Number of Credit Inquiries", min_value=0, value=0)
                outstanding_debt = st.number_input("Outstanding Debt", min_value=0.0, value=0.0)
                credit_utilization = st.slider("Credit Utilization Ratio (%)", min_value=0.0, max_value=100.0, value=30.0)
                total_emi = st.number_input("Total EMI per Month", min_value=0.0, value=0.0)
                amount_invested = st.number_input("Amount Invested Monthly", min_value=0.0, value=0.0)
                monthly_balance = st.number_input("Monthly Balance", value=0.0)
            
            # Additional fields
            st.markdown("### Additional Information")
            col3, col4, col5 = st.columns(3)
            
            with col3:
                credit_mix = st.selectbox("Credit Mix", ["Good", "Standard", "Bad"])
                payment_min_amount = st.selectbox("Payment of Min Amount", ["Yes", "No"])
            
            with col4:
                payment_behaviour = st.selectbox("Payment Behaviour", [
                    "Low_spent_Small_value_payments", "Low_spent_Medium_value_payments",
                    "Low_spent_Large_value_payments", "High_spent_Small_value_payments",
                    "High_spent_Medium_value_payments", "High_spent_Large_value_payments"
                ])
            
            with col5:
                credit_history_age = st.selectbox("Credit History Age", [
                    "1 year", "2 years", "3 years", "4 years", "5 years",
                    "6 years", "7 years", "8 years", "9 years", "10+ years"
                ])
            
            # Submit button
            if st.form_submit_button("🔮 Predict Credit Score"):
                # Prepare data
                prediction_data = {
                    "Age": age,
                    "Annual_Income": annual_income,
                    "Monthly_Inhand_Salary": monthly_salary,
                    "Num_Bank_Accounts": num_bank_accounts,
                    "Num_Credit_Card": num_credit_cards,
                    "Interest_Rate": interest_rate,
                    "Num_of_Loan": num_loans,
                    "Delay_from_due_date": delay_from_due,
                    "Num_of_Delayed_Payment": num_delayed_payments,
                    "Changed_Credit_Limit": changed_credit_limit,
                    "Num_Credit_Inquiries": num_credit_inquiries,
                    "Outstanding_Debt": outstanding_debt,
                    "Credit_Utilization_Ratio": credit_utilization,
                    "Total_EMI_per_month": total_emi,
                    "Amount_invested_monthly": amount_invested,
                    "Monthly_Balance": monthly_balance,
                    "Occupation": occupation,
                    "Credit_Mix": credit_mix,
                    "Payment_of_Min_Amount": payment_min_amount,
                    "Payment_Behaviour": payment_behaviour,
                    "Credit_History_Age": credit_history_age
                }
                
                # Make prediction
                with st.spinner("🔮 Making prediction..."):
                    result = self.predict_credit_score(prediction_data)
                
                if result:
                    self.display_prediction_result(result)
    
    def display_prediction_result(self, result: Dict[str, Any]):
        """Display prediction results."""
        st.markdown('<div class="prediction-card">', unsafe_allow_html=True)
        
        # Prediction
        prediction = result.get('prediction', 'Unknown')
        confidence = result.get('confidence', 0.0)
        
        # Color coding based on prediction
        if prediction == 'Good':
            color = '#4ECDC4'
            emoji = '🟢'
        elif prediction == 'Standard':
            color = '#FFD93D'
            emoji = '🟡'
        else:
            color = '#FF6B6B'
            emoji = '🔴'
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Prediction", f"{emoji} {prediction}")
        
        with col2:
            st.metric("Confidence", f"{confidence:.1%}")
        
        with col3:
            st.metric("Model Version", result.get('model_version', 'Unknown'))
        
        # Probabilities
        st.markdown("### Prediction Probabilities")
        probabilities = result.get('probability', {})
        
        if probabilities:
            prob_df = pd.DataFrame(list(probabilities.items()), columns=['Class', 'Probability'])
            prob_df['Probability'] = prob_df['Probability'].apply(lambda x: f"{x:.1%}")
            
            # Create bar chart
            fig = px.bar(
                prob_df, 
                x='Class', 
                y='Probability',
                color='Class',
                color_discrete_map={
                    'Good': '#4ECDC4',
                    'Standard': '#FFD93D',
                    'Poor': '#FF6B6B'
                }
            )
            fig.update_layout(
                title="Prediction Probabilities",
                xaxis_title="Credit Score Class",
                yaxis_title="Probability",
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def render_batch_prediction(self):
        """Render batch prediction interface."""
        st.subheader("📊 Batch Credit Score Prediction")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Upload CSV file with customer data",
            type=['csv'],
            help="CSV file should contain columns matching the single prediction form"
        )
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.success(f"✅ File uploaded successfully! {len(df)} records found.")
                
                # Display preview
                st.markdown("### Data Preview")
                st.dataframe(df.head(), use_container_width=True)
                
                # Validate columns
                required_columns = [
                    "Age", "Annual_Income", "Monthly_Inhand_Salary", "Num_Bank_Accounts",
                    "Num_Credit_Card", "Interest_Rate", "Num_of_Loan", "Delay_from_due_date",
                    "Num_of_Delayed_Payment", "Changed_Credit_Limit", "Num_Credit_Inquiries",
                    "Outstanding_Debt", "Credit_Utilization_Ratio", "Total_EMI_per_month",
                    "Amount_invested_monthly", "Monthly_Balance", "Occupation", "Credit_Mix",
                    "Payment_of_Min_Amount", "Payment_Behaviour", "Credit_History_Age"
                ]
                
                missing_columns = set(required_columns) - set(df.columns)
                if missing_columns:
                    st.error(f"❌ Missing required columns: {list(missing_columns)}")
                else:
                    st.success("✅ All required columns are present!")
                    
                    if st.button("🔮 Run Batch Prediction"):
                        with st.spinner("Processing batch prediction..."):
                            # Convert DataFrame to list of dictionaries
                            records = df.to_dict('records')
                            
                            # Make predictions (simulate batch processing)
                            results = []
                            progress_bar = st.progress(0)
                            
                            for i, record in enumerate(records[:10]):  # Limit to 10 for demo
                                result = self.predict_credit_score(record)
                                if result:
                                    results.append(result)
                                
                                progress_bar.progress((i + 1) / min(len(records), 10))
                            
                            if results:
                                st.success(f"✅ Completed {len(results)} predictions!")
                                
                                # Display results
                                results_df = pd.DataFrame([
                                    {
                                        'Prediction': r.get('prediction', 'Unknown'),
                                        'Confidence': r.get('confidence', 0.0),
                                        'Timestamp': r.get('timestamp', 'Unknown')
                                    }
                                    for r in results
                                ])
                                
                                st.markdown("### Batch Results")
                                st.dataframe(results_df, use_container_width=True)
                                
                                # Download results
                                csv = results_df.to_csv(index=False)
                                st.download_button(
                                    label="📥 Download Results",
                                    data=csv,
                                    file_name=f"credit_score_predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                    mime="text/csv"
                                )
                
            except Exception as e:
                st.error(f"❌ Error reading file: {str(e)}")
    
    def render_prediction_history(self):
        """Render prediction history."""
        st.subheader("📈 Prediction History")
        
        if not self.session_state.predictions_history:
            st.info("No predictions made yet. Start by making a prediction!")
            return
        
        # Convert history to DataFrame
        history_data = []
        for entry in self.session_state.predictions_history:
            history_data.append({
                'Timestamp': entry['timestamp'],
                'Prediction': entry['prediction'].get('prediction', 'Unknown'),
                'Confidence': entry['prediction'].get('confidence', 0.0),
                'Age': entry['input'].get('Age', 'N/A'),
                'Annual_Income': entry['input'].get('Annual_Income', 'N/A'),
                'Occupation': entry['input'].get('Occupation', 'N/A')
            })
        
        history_df = pd.DataFrame(history_data)
        
        # Display history
        st.dataframe(history_df, use_container_width=True)
        
        # Statistics
        if len(history_df) > 0:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Predictions", len(history_df))
            
            with col2:
                avg_confidence = history_df['Confidence'].mean()
                st.metric("Average Confidence", f"{avg_confidence:.1%}")
            
            with col3:
                most_common = history_df['Prediction'].mode().iloc[0] if not history_df['Prediction'].mode().empty else 'N/A'
                st.metric("Most Common Prediction", most_common)
            
            # Prediction distribution chart
            fig = px.pie(
                history_df, 
                names='Prediction',
                title="Prediction Distribution",
                color_discrete_map={
                    'Good': '#4ECDC4',
                    'Standard': '#FFD93D',
                    'Poor': '#FF6B6B'
                }
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def render_about_page(self):
        """Render about page."""
        st.subheader("ℹ️ About QuantumFinance Credit Score")
        
        st.markdown("""
        ### 🏦 About the Project
        
        This application provides a user-friendly interface for the QuantumFinance Credit Score 
        Classification API. It allows partners to easily predict credit scores for their customers 
        using machine learning models.
        
        ### 🔧 Features
        
        - **Single Prediction**: Make individual credit score predictions
        - **Batch Prediction**: Process multiple customers at once
        - **Real-time API**: Secure and fast predictions
        - **History Tracking**: View prediction history and statistics
        - **User Authentication**: Secure access control
        
        ### 📊 Model Information
        
        The credit score classification model uses Random Forest algorithm to predict 
        three credit score categories:
        
        - 🟢 **Good**: Excellent credit score
        - 🟡 **Standard**: Average credit score  
        - 🔴 **Poor**: Below average credit score
        
        ### 🔐 Security
        
        - JWT token-based authentication
        - Rate limiting to prevent abuse
        - Secure API endpoints
        - Role-based access control
        
        ### 📈 API Endpoints
        
        - `POST /predict`: Single prediction
        - `POST /predict/batch`: Batch prediction
        - `GET /health`: Health check
        - `GET /model/info`: Model information
        - `POST /auth/login`: User authentication
        
        ### 🛠️ Technical Stack
        
        - **Backend**: FastAPI, Python, Scikit-learn
        - **Frontend**: Streamlit, Plotly
        - **Authentication**: JWT, bcrypt
        - **MLOps**: MLflow, DVC
        - **Containerization**: Docker
        
        ### 📞 Support
        
        For technical support or questions, please contact the QuantumFinance team.
        """)
    
    def run(self):
        """Run the application."""
        if not self.session_state.authenticated:
            self.render_login_page()
        else:
            self.render_dashboard()


# Run the application
if __name__ == "__main__":
    app = CreditScoreApp()
    app.run() 