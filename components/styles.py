"""
Professional CSS Styling for DeepFake Detection System
Bright Modern Theme with Purple/Blue Accents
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
        
        /* Main Background - Very Bright White */
        .main {
            background: #ffffff;
            color: #000000;
        }
        
        /* Force all text to be very dark and visible */
        h1, h2, h3, h4, h5, h6 {
            color: #000000 !important;
            font-weight: 800 !important;
        }
        
        p, span, div, label {
            color: #1a202c !important;
            font-weight: 500 !important;
        }
        
        /* Streamlit default text */
        .stMarkdown, .stText {
            color: #000000 !important;
        }
        
        /* Make all inputs highly visible */
        input, textarea, select {
            color: #000000 !important;
            font-weight: 600 !important;
            font-size: 1.1rem !important;
        }
        
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        
        /* Sidebar Styling - High Visibility */
        [data-testid="stSidebar"] {
            background: #f8f9fa;
            border-right: 4px solid #667eea;
        }
        
        [data-testid="stSidebar"] .block-container {
            background: transparent;
        }
        
        [data-testid="stSidebar"] * {
            color: #000000 !important;
            font-weight: 600 !important;
        }
        
        /* Header Styling */
        .app-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 60%, #f093fb 100%);
            padding: 3rem 2rem;
            border-radius: 20px;
            text-align: center;
            color: white;
            margin-bottom: 2rem;
            box-shadow: 0 15px 50px rgba(102, 126, 234, 0.4);
            border: 2px solid rgba(255, 255, 255, 0.3);
        }
        
        .app-header h1 {
            font-size: 3.2rem;
            font-weight: 900;
            margin: 0;
            text-shadow: 2px 2px 10px rgba(0,0,0,0.2);
            letter-spacing: -1px;
        }
        
        .app-header p {
            font-size: 1.3rem;
            margin-top: 0.8rem;
            opacity: 0.95;
            font-weight: 400;
        }
        
        .app-subheader {
            font-size: 0.95rem;
            margin-top: 0.8rem;
            opacity: 0.9;
            font-weight: 500;
            font-style: italic;
        }
        
        /* Metric Cards */
        .metric-card {
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
            border-radius: 16px;
            padding: 2rem;
            border: 2px solid #e1e8ed;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.08);
            transition: all 0.3s ease;
        }
        
        .metric-card:hover {
            transform: translateY(-8px);
            box-shadow: 0 15px 40px rgba(102, 126, 234, 0.3);
            border-color: #667eea;
        }
        
        .metric-value {
            font-size: 3rem;
            font-weight: 900;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin: 0;
        }
        
        .metric-label {
            font-size: 1rem;
            color: #6c757d;
            margin-top: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1.2px;
        }
        
        /* Result Badges */
        .result-badge {
            font-size: 3rem;
            font-weight: 900;
            padding: 2.5rem;
            border-radius: 20px;
            text-align: center;
            margin: 2rem 0;
            box-shadow: 0 10px 40px rgba(0,0,0,0.15);
            animation: fadeIn 0.6s ease-in;
            border: 3px solid rgba(255, 255, 255, 0.5);
        }
        
        @keyframes fadeIn {
            from {opacity: 0; transform: scale(0.95);}
            to {opacity: 1; transform: scale(1);}
        }
        
        .badge-real {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: white;
            text-shadow: 2px 2px 6px rgba(0,0,0,0.2);
        }
        
        .badge-fake {
            background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
            color: white;
            text-shadow: 2px 2px 6px rgba(0,0,0,0.2);
        }
        
        /* Info Boxes */
        .info-box {
            background: white;
            border-left: 5px solid #667eea;
            padding: 1.8rem;
            border-radius: 12px;
            margin: 1.5rem 0;
            border: 2px solid #e1e8ed;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        }
        
        .info-box h3, .info-box h4 {
            color: #667eea;
            margin-top: 0;
        }
        
        .info-box p {
            color: #2c3e50;
            line-height: 1.6;
        }
        
        .success-box {
            background: white;
            border-left: 5px solid #38ef7d;
            padding: 1.8rem;
            border-radius: 12px;
            margin: 1.5rem 0;
            border: 2px solid #e1e8ed;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        }
        
        .success-box h4 {
            color: #38ef7d;
            margin-top: 0;
        }
        
        .warning-box {
            background: white;
            border-left: 5px solid #f45c43;
            padding: 1.8rem;
            border-radius: 12px;
            margin: 1.5rem 0;
            border: 2px solid #e1e8ed;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        }
        
        .warning-box h4 {
            color: #f45c43;
            margin-top: 0;
        }
        
        /* Buttons - Super Visible */
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white !important;
            border: none;
            padding: 1.2rem 3rem;
            font-size: 1.3rem;
            font-weight: 900;
            border-radius: 15px;
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5);
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            width: 100%;
        }
        
        .stButton > button:hover {
            transform: translateY(-5px) scale(1.05);
            box-shadow: 0 15px 45px rgba(102, 126, 234, 0.7);
        }
        
        .stButton > button:active {
            transform: translateY(-2px) scale(1.02);
        }
        
        /* File Uploader - Super Visible */
        [data-testid="stFileUploader"] {
            border: 5px dashed #667eea;
            border-radius: 20px;
            padding: 3rem;
            background: #f0f4ff;
            transition: all 0.3s ease;
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
        }
        
        [data-testid="stFileUploader"]:hover {
            border-color: #764ba2;
            background: #e6edff;
            box-shadow: 0 12px 35px rgba(102, 126, 234, 0.3);
            transform: scale(1.02);
        }
        
        [data-testid="stFileUploader"] > label {
            font-size: 1.4rem !important;
            font-weight: 900 !important;
            color: #000000 !important;
        }
        
        /* Improve input field visibility */
        .stTextInput > div > div > input,
        .stNumberInput > div > div > input,
        .stTextArea textarea {
            background-color: #ffffff !important;
            color: #000000 !important;
            border: 3px solid #667eea !important;
            font-size: 1.1rem !important;
            font-weight: 700 !important;
            padding: 12px !important;
        }
        
        .stTextInput > div > div > input:focus,
        .stNumberInput > div > div > input:focus,
        .stTextArea textarea:focus {
            border-color: #764ba2 !important;
            box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.3) !important;
            background: #f0f4ff !important;
        }
        
        /* Improve selectbox visibility */
        .stSelectbox > div > div > div {
            background-color: #ffffff !important;
            color: #000000 !important;
            font-weight: 700 !important;
            border: 3px solid #667eea !important;
            font-size: 1.1rem !important;
        }
        
        /* All labels must be very visible */
        .stSlider > label,
        .stRadio > label,
        .stCheckbox > label,
        .stSelectbox > label,
        .stTextInput > label,
        .stNumberInput > label {
            color: #000000 !important;
            font-weight: 800 !important;
            font-size: 1.1rem !important;
        }
        
        /* File uploader text */
        [data-testid="stFileUploader"] span,
        [data-testid="stFileUploader"] label,
        [data-testid="stFileUploader"] p {
            color: #000000 !important;
            font-weight: 700 !important;
            font-size: 1.1rem !important;
        }
        
        /* Download button */
        .stDownloadButton > button {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%) !important;
            color: white !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 0.8rem 2rem !important;
            box-shadow: 0 6px 20px rgba(17, 153, 142, 0.4) !important;
        }
        
        .stDownloadButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(17, 153, 142, 0.5) !important;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            background-color: white;
            padding: 12px;
            border-radius: 12px;
            border: 2px solid #e1e8ed;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        }
        
        .stTabs [data-baseweb="tab"] {
            height: 55px;
            padding: 12px 28px;
            background-color: transparent;
            border-radius: 10px;
            color: #6c757d;
            font-weight: 700;
            font-size: 1rem;
            transition: all 0.3s ease;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background-color: #f8f9fa;
            color: #667eea;
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        /* Progress Bar */
        .stProgress > div > div > div {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            border-radius: 10px;
        }
        
        /* Metrics */
        [data-testid="stMetricValue"] {
            font-size: 2.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        [data-testid="stMetricLabel"] {
            color: #6c757d;
            font-weight: 600;
            font-size: 1rem;
        }
        
        /* DataFrames/Tables */
        .dataframe {
            background-color: white !important;
            border: 2px solid #e1e8ed !important;
            border-radius: 12px !important;
        }
        
        .dataframe thead tr th {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            color: white !important;
            font-weight: 700 !important;
            padding: 12px !important;
        }
        
        .dataframe tbody tr {
            background-color: white !important;
            border-bottom: 1px solid #e1e8ed !important;
        }
        
        .dataframe tbody tr:hover {
            background-color: #f8f9fa !important;
        }
        
        /* Images */
        [data-testid="stImage"] {
            border-radius: 16px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
            border: 2px solid #e1e8ed;
        }
        
        /* Video Player */
        video {
            border-radius: 16px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
            border: 2px solid #e1e8ed;
        }
        
        /* Sliders */
        .stSlider > div > div > div > div {
            background-color: #667eea !important;
        }
        
        /* Text Inputs */
        .stTextInput > div > div > input {
            background-color: white;
            color: #2c3e50;
            border: 2px solid #e1e8ed;
            border-radius: 10px;
            padding: 12px;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2);
        }
        
        /* Select Boxes */
        .stSelectbox > div > div {
            background-color: white;
            border: 2px solid #e1e8ed;
            border-radius: 10px;
        }
        
        /* Hide Streamlit Elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .stDeployButton {visibility: hidden;}
        
        /* Section Divider */
        .divider {
            height: 3px;
            background: linear-gradient(90deg, transparent 0%, #667eea 50%, transparent 100%);
            border-radius: 10px;
            margin: 2.5rem 0;
        }
        
        /* Headings */
        h1, h2, h3 {
            color: #2c3e50;
            font-weight: 800;
        }
        
        h1 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        /* Paragraph text */
        p {
            color: #6c757d;
            line-height: 1.7;
        }
        
        /* Links */
        a {
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }
        
        a:hover {
            color: #764ba2;
            text-decoration: underline;
        }
        
        /* Success/Error/Warning/Info messages */
        .stSuccess {
            background-color: #d4edda;
            border: 2px solid #c3e6cb;
            border-radius: 10px;
            color: #155724;
        }
        
        .stError {
            background-color: #f8d7da;
            border: 2px solid #f5c6cb;
            border-radius: 10px;
            color: #721c24;
        }
        
        .stWarning {
            background-color: #fff3cd;
            border: 2px solid #ffeaa7;
            border-radius: 10px;
            color: #856404;
        }
        
        .stInfo {
            background-color: #d1ecf1;
            border: 2px solid #bee5eb;
            border-radius: 10px;
            color: #0c5460;
        }
        
        /* Spinner */
        .stSpinner > div {
            border-top-color: #667eea !important;
        }
        
        /* Developer Credits */
        .developer-card {
            background: white;
            border-radius: 12px;
            padding: 1.5rem;
            border: 2px solid #e1e8ed;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
            text-align: center;
            transition: all 0.3s ease;
        }
        
        .developer-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
            border-color: #667eea;
        }
        
        .developer-name {
            font-size: 1.2rem;
            font-weight: 700;
            color: #2c3e50;
            margin: 0.5rem 0;
        }
        
        .developer-id {
            font-size: 0.95rem;
            color: #667eea;
            font-weight: 600;
        }
        
        /* Mobile Responsive */
        @media only screen and (max-width: 768px) {
            .app-header h1 {font-size: 2.2rem !important;}
            .app-header p {font-size: 1rem !important;}
            .result-badge {font-size: 2.2rem !important; padding: 2rem !important;}
            .metric-value {font-size: 2.2rem !important;}
            .metric-label {font-size: 0.85rem !important;}
            .stButton > button {padding: 0.9rem 1.8rem !important; font-size: 1rem !important;}
        }
    </style>
    """, unsafe_allow_html=True)


def create_metric_card(label, value, card_type="primary"):
    """Create a styled metric card with colored theme"""
    
    if card_type == "danger":
        gradient = "linear-gradient(135deg, #eb3349 0%, #f45c43 100%)"
        icon = "🚨"
    elif card_type == "success":
        gradient = "linear-gradient(135deg, #11998e 0%, #38ef7d 100%)"
        icon = "✅"
    elif card_type == "warning":
        gradient = "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
        icon = "⚠️"
    else:  # primary
        gradient = "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
        icon = "📊"
    
    st.markdown(f"""
    <div style='background: white; border-radius: 12px; padding: 1.5rem;
                border: 2px solid #e1e8ed; box-shadow: 0 4px 15px rgba(0,0,0,0.05);
                text-align: center;'>
        <div style='font-size: 1.8rem; margin-bottom: 0.5rem;'>{icon}</div>
        <div style='font-size: 2.5rem; font-weight: 800; 
                    background: {gradient};
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    background-clip: text;'>{value}</div>
        <div style='color: #6c757d; font-weight: 600; font-size: 0.9rem; 
                    text-transform: uppercase; letter-spacing: 1px; margin-top: 0.5rem;'>{label}</div>
    </div>
    """, unsafe_allow_html=True)


def create_result_badge(prediction, confidence):
    """Create a styled result badge with confidence"""
    if prediction == "REAL":
        gradient = "linear-gradient(135deg, #11998e 0%, #38ef7d 100%)"
        icon = "✅"
    else:
        gradient = "linear-gradient(135deg, #eb3349 0%, #f45c43 100%)"
        icon = "🚨"
    
    st.markdown(f"""
    <div style='background: {gradient}; color: white; font-size: 2.5rem; 
                font-weight: 900; padding: 2rem; border-radius: 16px; text-align: center;
                box-shadow: 0 10px 40px rgba(0,0,0,0.15); border: 3px solid rgba(255,255,255,0.3);
                animation: fadeIn 0.6s ease-in; margin: 1.5rem 0;'>
        <div>{icon} {prediction}</div>
        <div style='font-size: 1.2rem; font-weight: 600; margin-top: 0.8rem; opacity: 0.95;'>
            Confidence: {confidence:.2f}%
        </div>
    </div>
    """, unsafe_allow_html=True)


def create_divider():
    """Create a styled section divider"""
    st.markdown("""
    <div style='height: 3px; background: linear-gradient(90deg, transparent 0%, #667eea 50%, transparent 100%);
                border-radius: 10px; margin: 2.5rem 0;'></div>
    """, unsafe_allow_html=True)


def create_developer_card(name, student_id):
    """Create a developer credit card with name and ID only"""
    st.markdown(f"""
    <div style='background: white; border-radius: 15px; padding: 2rem;
                border: 3px solid #667eea; box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
                text-align: center; transition: all 0.3s ease;'>
        <div style='font-size: 3rem; margin-bottom: 1rem;'>👤</div>
        <div style='font-size: 1.4rem; font-weight: 800; color: #1a202c; margin: 0.8rem 0;'>{name}</div>
        <div style='font-size: 1.1rem; color: #667eea; font-weight: 700; padding: 0.5rem 1rem;
                    background: #f0f4ff; border-radius: 8px; display: inline-block;'>{student_id}</div>
    </div>
    """, unsafe_allow_html=True)
