"""
Professional CSS Styling for DeepFake Detection System
Dark Navy Theme with Cyan/Violet Accents
"""

import streamlit as st


def apply_custom_css():
    """Apply custom CSS styling to the Streamlit app"""
    
    st.markdown("""
    <style>
        /* Import Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
        
        /* Global Styles */
        * {
            font-family: 'Inter', sans-serif;
        }
        
        /* Main Background - Dark Navy */
        .main {
            background-color: #0f1419;
            color: #e1e8ed;
        }
        
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            background-color: #0f1419;
        }
        
        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1a1f2e 0%, #0f1419 100%);
            border-right: 1px solid #2a3f5f;
        }
        
        [data-testid="stSidebar"] .block-container {
            background: transparent;
        }
        
        /* Header Styling */
        .app-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 60%, #f093fb 100%);
            padding: 2.5rem 2rem;
            border-radius: 16px;
            text-align: center;
            color: white;
            margin-bottom: 2rem;
            box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .app-header h1 {
            font-size: 2.8rem;
            font-weight: 900;
            margin: 0;
            text-shadow: 2px 2px 8px rgba(0,0,0,0.3);
            letter-spacing: -0.5px;
        }
        
        .app-header p {
            font-size: 1.1rem;
            margin-top: 0.8rem;
            opacity: 0.95;
            font-weight: 400;
        }
        
        /* Metric Cards */
        .metric-card {
            background: linear-gradient(135deg, #1e2838 0%, #1a1f2e 100%);
            border-radius: 12px;
            padding: 1.5rem;
            border: 1px solid #2a3f5f;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 30px rgba(102, 126, 234, 0.4);
            border-color: #667eea;
        }
        
        .metric-value {
            font-size: 2.5rem;
            font-weight: 900;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin: 0;
        }
        
        .metric-label {
            font-size: 0.9rem;
            color: #8899a6;
            margin-top: 0.5rem;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        /* Result Badges */
        .result-badge {
            font-size: 2.5rem;
            font-weight: 900;
            padding: 2rem;
            border-radius: 16px;
            text-align: center;
            margin: 2rem 0;
            box-shadow: 0 8px 30px rgba(0,0,0,0.3);
            animation: fadeIn 0.6s ease-in;
            border: 2px solid rgba(255, 255, 255, 0.1);
        }
        
        @keyframes fadeIn {
            from {opacity: 0; transform: scale(0.95);}
            to {opacity: 1; transform: scale(1);}
        }
        
        .badge-real {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: white;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .badge-fake {
            background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
            color: white;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        /* Info Boxes */
        .info-box {
            background: #1e2838;
            border-left: 4px solid #667eea;
            padding: 1.5rem;
            border-radius: 8px;
            margin: 1.5rem 0;
            border: 1px solid #2a3f5f;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }
        
        .success-box {
            background: #1e2838;
            border-left: 4px solid #38ef7d;
            padding: 1.5rem;
            border-radius: 8px;
            margin: 1.5rem 0;
            border: 1px solid #2a3f5f;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }
        
        .warning-box {
            background: #1e2838;
            border-left: 4px solid #f45c43;
            padding: 1.5rem;
            border-radius: 8px;
            margin: 1.5rem 0;
            border: 1px solid #2a3f5f;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }
        
        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 0.75rem 2rem;
            font-size: 1rem;
            font-weight: 600;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            width: 100%;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
        }
        
        .stButton > button:active {
            transform: translateY(0px);
        }
        
        /* File Uploader */
        [data-testid="stFileUploader"] {
            border: 2px dashed #667eea;
            border-radius: 12px;
            padding: 2rem;
            background: #1e2838;
            transition: all 0.3s ease;
        }
        
        [data-testid="stFileUploader"]:hover {
            border-color: #764ba2;
            background: #252d3d;
        }
        
        [data-testid="stFileUploader"] > label {
            font-size: 1.1rem !important;
            font-weight: 600 !important;
            color: #667eea !important;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: #1a1f2e;
            padding: 10px;
            border-radius: 10px;
            border: 1px solid #2a3f5f;
        }
        
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            padding: 10px 24px;
            background-color: transparent;
            border-radius: 8px;
            color: #8899a6;
            font-weight: 600;
            font-size: 0.95rem;
            transition: all 0.3s ease;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background-color: #252d3d;
            color: #e1e8ed;
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        /* Progress Bar */
        .stProgress > div > div > div {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            border-radius: 10px;
        }
        
        /* Metrics */
        [data-testid="stMetricValue"] {
            font-size: 2rem;
            font-weight: 700;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        [data-testid="stMetricLabel"] {
            color: #8899a6;
            font-weight: 500;
        }
        
        /* DataFrames/Tables */
        .dataframe {
            background-color: #1e2838 !important;
            color: #e1e8ed !important;
            border: 1px solid #2a3f5f !important;
        }
        
        .dataframe thead tr th {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            color: white !important;
            font-weight: 600 !important;
        }
        
        .dataframe tbody tr {
            background-color: #1a1f2e !important;
            border-bottom: 1px solid #2a3f5f !important;
        }
        
        .dataframe tbody tr:hover {
            background-color: #252d3d !important;
        }
        
        /* Images */
        [data-testid="stImage"] {
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            border: 1px solid #2a3f5f;
        }
        
        /* Video Player */
        video {
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            border: 1px solid #2a3f5f;
        }
        
        /* Sliders */
        .stSlider > div > div > div > div {
            background-color: #667eea !important;
        }
        
        /* Text Inputs */
        .stTextInput > div > div > input {
            background-color: #1e2838;
            color: #e1e8ed;
            border: 1px solid #2a3f5f;
            border-radius: 8px;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 1px #667eea;
        }
        
        /* Select Boxes */
        .stSelectbox > div > div {
            background-color: #1e2838;
            border: 1px solid #2a3f5f;
            border-radius: 8px;
        }
        
        /* Hide Streamlit Elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .stDeployButton {visibility: hidden;}
        
        /* Section Divider */
        .divider {
            height: 2px;
            background: linear-gradient(90deg, transparent 0%, #667eea 50%, transparent 100%);
            border-radius: 10px;
            margin: 2rem 0;
        }
        
        /* Headings */
        h1, h2, h3 {
            color: #e1e8ed;
            font-weight: 700;
        }
        
        h1 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        /* Paragraph text */
        p {
            color: #8899a6;
        }
        
        /* Links */
        a {
            color: #667eea;
            text-decoration: none;
        }
        
        a:hover {
            color: #764ba2;
            text-decoration: underline;
        }
        
        /* Success/Error/Warning/Info messages */
        .stAlert {
            background-color: #1e2838;
            border: 1px solid #2a3f5f;
            border-radius: 8px;
        }
        
        /* Spinner */
        .stSpinner > div {
            border-top-color: #667eea !important;
        }
        
        /* Mobile Responsive */
        @media only screen and (max-width: 768px) {
            .app-header h1 {font-size: 2rem !important;}
            .app-header p {font-size: 0.9rem !important;}
            .result-badge {font-size: 2rem !important; padding: 1.5rem !important;}
            .metric-value {font-size: 2rem !important;}
            .metric-label {font-size: 0.8rem !important;}
        }
    </style>
    """, unsafe_allow_html=True)


def create_metric_card(value, label, icon="📊"):
    """Create a styled metric card"""
    return f"""
    <div class="metric-card">
        <div style="text-align: center;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">{icon}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
    </div>
    """


def create_result_badge(prediction):
    """Create a styled result badge"""
    badge_class = "badge-real" if prediction == "REAL" else "badge-fake"
    icon = "✅" if prediction == "REAL" else "⚠️"
    
    return f"""
    <div class="result-badge {badge_class}">
        {icon} {prediction}
    </div>
    """


def create_divider():
    """Create a styled section divider"""
    return '<div class="divider"></div>'
