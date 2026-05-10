import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
from datetime import datetime
import numpy as np

# ==========================================
# 1. ELITE UI & THEME CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="AURORA ELITE | Unified Global Exam Portal",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-End CSS (Neumorphic & Dark Gold Theme)
st.markdown("""
    <style>
    @import url('https://googleapis.com');
    
    :root {
        --primary: #D4AF37; /* Royal Gold */
        --bg-dark: #050505;
        --card-bg: rgba(255, 255, 255, 0.04);
    }

    .stApp {
        background: radial-gradient(circle at center, #111 0%, #000 100%);
        font-family: 'Montserrat', sans-serif;
        color: #E0E0E0;
    }

    /* Luxury Header Animation */
    .mega-header {
        font-family: 'Syncopate', sans-serif;
        background: linear-gradient(90deg, #B8860B, #FFD700, #B8860B);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 50px;
        text-align: center;
        letter-spacing: 12px;
        font-weight: 700;
        margin-bottom: 5px;
        text-transform: uppercase;
    }

    /* Card Styling */
    .glass-card {
        background: var(--card-bg);
        border: 1px solid rgba(212, 175, 55, 0.2);
        padding: 35px;
        border-radius: 25px;
        backdrop-filter: blur(15px);
        margin-bottom: 25px;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: var(--primary);
        box-shadow: 0 0 40px rgba(212, 175, 55, 0.15);
    }

    /* Professional Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(0,0,0,0.8) !important;
        border-right: 1px solid var(--primary);
    }

    /* Metric Boxes */
    .metric-box {
        text-align: center;
        padding: 15px;
        border-radius: 15px;
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 2. CORE DATABASE SYSTEM
# ==========================================
# Note: On Streamlit Cloud, session_state is shared per session. 
# For permanent global storage across all users, connect a Google Sheet.
if 'quiz_db' not in st.session_state: st.session_state.quiz_db = []
if 'results_db' not in st.session_state: st.session_state.results_db = []
if 'exam_status' not in st.session_state: st.session_state.exam_status = "Inactive"

# ==========================================
# 3. SIDEBAR NAVIGATION & LOGIC
# ==========================================
with st.sidebar:
    st.markdown("<h1 style='color:#D4AF37; text-align:center;'>AURORA ENGINE</h1>", unsafe_allow_html=True)
    st.divider()
    nav = st.radio("Navigation Hub", ["🏛 Examination Hall", "🔑 Teacher Command", "📈 Master Analytics"])
    st.divider()
    st.markdown("### 📡 System Status")
    st.success(f"Status: {st.session_state.exam_status}")
    st.caption(f"Last Sync: {datetime.now().strftime('%H:%M:%S')}")

# ==========================================
# 4. 🏛 EXAMINATION HALL (Student Mobile View)
# ==========================================
if nav == "🏛 Examination Hall":
    st.markdown('<p class="mega-header">QUIZ HALL</p>', unsafe_allow_html=True)
    
    if not st.session_state.quiz_db:
        st.warning("⏳ Access Denied. The teacher has not broadcasted the exam yet.")
        st.info("Tip: If you are the teacher, switch to 'Teacher Command' to upload the CSV.")
    else:
        with st.container():
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            col_a, col_b = st.columns([2,1])
            with col_a:
                st_name = st.text_input("Enter Full Name", placeholder="e.g. Ahmed Khan")
            with col_b:
                st_id = st.text_input("Roll Number")
            st.markdown('</div>', unsafe_allow_html=True)

            with st.form("pro_exam"):
                student_answers = {}
                for idx, item in enumerate(st.session_state.quiz_db):
                    st.markdown(f"""
                    <div class="glass-card">
                        <p style="color:#D4AF37; font-weight:bold; margin-bottom:5px;">QUESTION {idx+1}</p>
                        <h4 style="margin-bottom:20px;">{item['Question']}</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    options = [str(item['Option A']), str(item['Option B']), str(item['Option C']), str(item['Option D'])]
                    student_answers[idx] = st.radio(f"Select answer for Q{idx+1}", options, key=f"q_{idx}", label_visibility="collapsed")
                
                st.divider()
                if st.form_submit_button("FINALIZE & DISPATCH ANSWERS"):
                    if not st_name:
                        st.error("Submission Failed: Candidate Name is Mandatory.")
                    else:
                        # Scoring Logic
                        score = sum(1 for i, q in enumerate(st.session_state.quiz_db) if student_answers[i] == str(q['Answer']))
                        percent = (score / len(st.session_state.quiz_db)) * 100
                        
                        entry = {
                            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "Name": st_name,
                            "Roll": st_id,
                            "Score": score,
                            "Total": len(st.session_state.quiz_db),
                            "Percentage": percent
                        }
                        st.session_state.results_db.append(entry)
                        st.balloons()
                        st.success(f"Examination Complete. Your secure response has been recorded.")

# ==========================================
# 5. 🔑 TEACHER COMMAND (Laptop Admin View)
# ==========================================
elif nav == "🔑 Teacher Command":
    st.markdown('<p class="mega-header">COMMAND CENTER</p>', unsafe_allow_html=True)
    
    pwd = st.text_input("Master Authorization Key", type="password")
    if pwd == "teacher2024":
        c1, c2 = st.columns([1, 1])
        
        with c1:
            st.markdown("### 📤 Upload Database")
            u_file = st.file_uploader("Drop MCQ CSV File", type="csv")
            if u_file:
                df = pd.read_csv(u_file)
                st.session_state.quiz_db = df.to_dict('records')
                st.session_state.exam_status = "LIVE"
                st.success(f"Broadcast Active: {len(df)} MCQs pushed to Cloud.")
        
        with c2:
            st.markdown("### ⚡ System Reset")
            if st.button("Purge All Results"):
                st.session_state.results_db = []
                st.experimental_rerun()
            if st.button("Emergency Lock System"):
                st.session_state.quiz_db = []
                st.session_state.exam_status = "Inactive"
                st.experimental_rerun()
    elif pwd:
        st.error("Invalid Credentials.")

# ==========================================
# 6. 📈 MASTER ANALYTICS (Results & Export)
# ==========================================
elif nav == "📈 Master Analytics":
    st.markdown('<p class="mega-header">ANALYTICS HUB</p>', unsafe_allow_html=True)
    
    admin_pwd = st.text_input("Admin Authorization", type="password")
    if admin_pwd == "admin123":
        if not st.session_state.results_db:
            st.info("The Scoreboard is currently empty. Waiting for student input.")
        else:
            res_df = pd.DataFrame(st.session_state.results_db)
            
            # --- DASHBOARD METRICS ---
            m1, m2, m3, m4 = st.columns(4)
            with m1: st.metric("Total Candidates", len(res_df))
            with m2: st.metric("Average Score", f"{res_df['Score'].mean():.2f}")
            with m3: st.metric("Pass Rate (>50%)", f"{(len(res_df[res_df['Percentage'] >= 50])/len(res_df))*100:.1f}%")
            with m4: st.metric("Peak Performance", res_df['Score'].max())
            
            st.divider()
            
            # --- VISUAL CHARTS ---
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Score Distribution")
                fig = px.bar(res_df, x="Name", y="Percentage", color="Percentage", color_continuous_scale='YlOrRd')
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("#### Performance Radar")
                st.dataframe(res_df, use_container_width=True)
            
            # --- EXPORT TO EXCEL/CSV ---
            csv = res_df.to_csv(index=False).encode('utf-8')
            st.download_button("📥 DOWNLOAD FULL EXCEL REPORT", csv, f"Results_{datetime.now().date()}.csv", "text/csv")
            
    elif admin_pwd:
        st.error("Access Denied.")

# ==========================================
# 7. FOOTER
# ==========================================
st.markdown("<br><br><p style='text-align:center; color:#555; font-size:12px;'>AURORA GLOBAL ENGINE v9.1 | DESIGNED BY AI FOR ELITE EDUCATORS</p>", unsafe_allow_html=True)
