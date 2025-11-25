import streamlit as st

def show_footer():
    """Display a small footer with black to light red gradient"""
    
    # Custom CSS for footer
    st.markdown("""
    <style>
    .footer {
        position: relative;
        bottom: 0;
        left: 0;
        width: 100%;
        text-align: center;
        color: white;
        font-size: 0.8rem;
        padding: 1rem;
        margin-top: 2rem;
        border-top: 1px solid #e0e0e0;
        background: linear-gradient(135deg, #000000 0%, #2D0000 25%, #5A0000 50%, #000000 75%, #000000 80%);
    }
    .footer-text {
        color: white;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.5);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Footer content
    st.markdown("""
    <div class="footer" style='padding: 100px;'>
        <div class="footer-text">DriveSmart Motors Management System | © 2024</div>
    </div>
    """, unsafe_allow_html=True)