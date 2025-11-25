import streamlit as st

def show_home():
    st.markdown("""
    <div style='position: relative; text-align: center; margin-bottom: 2rem;'>
        <img src='https://www.spinny.com/blog/wp-content/uploads/2024/09/videoframe_0.webp' 
             style='width: 100%; height: 650px; object-fit: cover; border-radius: 10px;'>
        <div style='position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);'>
            <h1 style='color: white; text-shadow: 2px 2px 4px #000000; margin: 0;'>CAR DEALER</h1>
            <p style='color: white; text-shadow: 2px 2px 4px #000000; margin: 0;'>Management System</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style='height: 5px; background: linear-gradient(90deg, #000000, #FF0000, #000000, #FF0000, #000000); margin: 2rem 0; border-radius: 3px;'></div>
    """, unsafe_allow_html=True) 
    

    # Quick Navigation
    st.markdown("<center><h3>Quick Navigation</h3></center>", unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    pages = ["Cars", "Customers", "Sales", "Services"]
    for i, page in enumerate(pages):
        with [col1, col2, col3, col4][i]:
            if st.button(f"**{page}**", use_container_width=True):
                st.session_state.page = page
                st.rerun()