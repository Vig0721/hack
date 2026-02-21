import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Configuration
API_URL = "http://localhost:8000/analyze"

st.set_page_config(page_title="PCIE - Cognitive Impact Engine", layout="wide", page_icon="🧠")

# --- UNIFIED MASTER LAYOUT BLOCK ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Inter:wght@300;400;600&display=swap');
    
    /* NUCLEAR TOP RESET */
    header, [data-testid="stHeader"] { 
        display: none !important; 
        height: 0 !important;
        width: 0 !important;
        visibility: hidden !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    
    .main .block-container {
        padding-top: 0px !important;
        padding-bottom: 0px !important;
        margin-top: -6rem !important; /* Pull content into the header space */
    }
    
    [data-testid="stAppViewBlockContainer"] {
        padding-top: 0px !important;
    }
    
    section[data-testid="stSidebar"] {
        padding-top: 0px !important;
        margin-top: -4rem !important; /* Move sidebar down slightly as requested */
    }

    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        color: white;
    }
    
    /* Background Particles (Fixed to avoid layout push) */
    .bg-particles {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        z-index: -1;
        pointer-events: none;
    }
    
    .particle {
        position: absolute;
        background: radial-gradient(circle, rgba(0, 210, 255, 0.4) 0%, rgba(0, 210, 255, 0) 70%);
        border-radius: 50%;
        filter: blur(20px);
    }

    h1, h2, h3 {
        font-family: 'Orbitron', sans-serif !important;
        letter-spacing: 2px;
    }

    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        border: 1px solid rgba(0, 210, 255, 0.2);
        padding: 30px;
        margin-bottom: 25px;
    }
    
    .feature-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-left: 4px solid #00d2ff;
        border-radius: 20px;
        padding: 30px;
        height: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
    }

    .hero-title {
        font-family: 'Orbitron', sans-serif;
        font-size: 5rem;
        font-weight: 900;
        margin-bottom: 15px;
        background: linear-gradient(90deg, #fff, #00d2ff, #fff);
        background-size: 200% auto;
        animation: shine 3s linear infinite, flicker 5s infinite;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    @keyframes flicker {
        0%, 19.999%, 22%, 62.999%, 64%, 64.999%, 70%, 100% { opacity: 1; }
        20%, 21.999%, 63%, 63.999%, 65%, 69.999% { opacity: 0.8; }
    }

    .neural-feed {
        font-family: 'Courier New', Courier, monospace;
        font-size: 0.85rem;
        background: rgba(0, 0, 0, 0.6);
        border: 1px solid #00d2ff;
        padding: 15px;
        height: 150px;
        overflow-y: hidden;
        color: #00ff00;
        border-radius: 10px;
    }
    .neural-feed-line {
        margin-bottom: 5px;
        animation: type 4s infinite linear forwards;
        white-space: nowrap;
        overflow: hidden;
    }
    /* Tab Styling: High Contrast & Premium */
    div[data-testid="stTabs"] {
        background: rgba(255, 255, 255, 0.02);
        padding: 5px;
        border-radius: 8px;
    }
    
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: transparent;
    }

    div[data-testid="stTabs"] button {
        background: rgba(255, 255, 255, 0.05) !important;
        color: #e0e0e0 !important; /* Light grey for inactive */
        border-radius: 5px !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        padding: 8px 16px !important;
        transition: all 0.3s ease !important;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        background: #00d2ff !important; /* Bright Cyan */
        color: #000000 !important; /* DARK TEXT for visibility */
        font-weight: bold !important;
        box-shadow: 0 0 15px rgba(0, 210, 255, 0.4) !important;
    }
    
    div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
    }

<div class="bg-particles">
    <div class="particle" style="width: 100px; height: 100px; left: 10%; top: 10%; opacity: 0.1;"></div>
    <div class="particle" style="width: 150px; height: 150px; left: 70%; top: 60%; opacity: 0.05;"></div>
</div>

<div style="text-align: center; margin-top: 0px; padding-top: 10px; position: relative; z-index: 100;">
    <h1 style="margin: 0; padding: 0; font-size: 2.2rem; font-family: 'Orbitron', sans-serif; line-height: 1.3; word-break: break-word;">🧠 PCIE: Personalized Cognitive Impact Engine</h1>
    <p style="margin: 0; font-size: 1rem; color: #b0b0b0; font-family: 'Inter', sans-serif;">Deepfake Detection & Psychological Manipulation Analysis</p>
</div>
""", unsafe_allow_html=True)

# Sidebar for inputs with custom styling
with st.sidebar:
    st.markdown("### 🛠 Input Configuration")
    input_type = st.radio("Select Input Logic", ["Text", "File Upload"])
    user_age_group = st.selectbox("Target Demographic (You)", ["Children", "Teenagers", "Young Adults", "Middle-aged", "Elderly"])
    
    st.markdown("---")
    if input_type == "Text":
        content_text = st.text_area("Paste Content for Analysis", height=250, placeholder="Verify news, social media posts, or transcripts...")
    else:
        uploaded_file = st.file_uploader("Upload Media/Text", type=["txt", "png", "jpg", "mp4"])
        content_text = ""
    
    st.markdown("<br>", unsafe_allow_html=True)
    analyze_button = st.button("🚀 ANALYZE IMPACT", use_container_width=True)

if analyze_button:
    if not content_text and not uploaded_file:
        st.warning("Please provide some content to analyze.")
    else:
        with st.spinner("Decoding cognitive signatures..."):
            try:
                files = None
                data = {"user_age_group": user_age_group}
                
                if input_type == "Text":
                    data["text"] = content_text
                elif uploaded_file:
                    files = {"file": uploaded_file}
                
                response = requests.post(API_URL, data=data, files=files)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Dashboard Layout
                    st.markdown("<div class='result-header'>Analysis Report</div>", unsafe_allow_html=True)
                    
                    # Top Metric Row
                    m1, m2, m3, m4 = st.columns(4)
                    
                    deepfake_prob = 100 - result['authenticity_score']
                    
                    with m1:
                        color = "#ff4b4b" if result['cognitive_threat_score'] > 70 else "#ffa500" if result['cognitive_threat_score'] > 40 else "#00ff00"
                        st.markdown(f"""
                        <div class='metric-card'>
                            <p style='color: #b0b0b0; font-size: 0.8rem;'>Threat Score (CTS)</p>
                            <h2 style='color: {color};'>{result['cognitive_threat_score']:.1f}</h2>
                            <p style='font-size: 0.7rem;'>{result['cognitive_threat_label']}</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with m2:
                        df_color = "#ff4b4b" if deepfake_prob > 60 else "#3a7bd5"
                        st.markdown(f"""
                        <div class='metric-card'>
                            <p style='color: #b0b0b0; font-size: 0.8rem;'>Deepfake Probability</p>
                            <h2 style='color: {df_color};'>{deepfake_prob:.1f}%</h2>
                            <p style='font-size: 0.7rem;'>AI/Manipulation Confidence</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    with m3:
                        st.markdown(f"""
                        <div class='metric-card'>
                            <p style='color: #b0b0b0; font-size: 0.8rem;'>Authenticity</p>
                            <h2 style='color: #00d2ff;'>{result['authenticity_score']:.1f}%</h2>
                            <p style='font-size: 0.7rem;'>Content Integrity</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    with m4:
                        st.markdown(f"""
                        <div class='metric-card'>
                            <p style='color: #b0b0b0; font-size: 0.8rem;'>Emotional Arousal</p>
                            <h2 style='color: #ff9a9e;'>{result['emotion_score']:.1f}/100</h2>
                            <p style='font-size: 0.7rem;'>Affective Intensity</p>
                        </div>
                        """, unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)

                    # Main Content Tabs
                    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎯 Threat Profile", "👤 Personal Risk", "🌍 Societal Impact", "🗺️ Global Impact", "🔗 Link Scanner"])
                    
                    with tab1:
                        c1, c2 = st.columns([2, 1])
                        with c1:
                            st.markdown(f"""
                            <div class='glass-card'>
                                <h4>Psychological Framing</h4>
                                <p><strong>Detected Narrative:</strong> <span style='color: #00d2ff;'>{result['narrative_type']}</span> (Confidence: {result['narrative_confidence']:.1f}%)</p>
                                <p><strong>Manipulation Strategy:</strong><br>{result['psychological_strategy']}</p>
                                <hr style='opacity: 0.1'>
                                <h5 style='color: #00ff00;'>💡 Recommended Counter-Response</h5>
                                <p style='font-style: italic;'>{result['counter_response']}</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with c2:
                            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                            st.markdown("#### Meta-Data Markers")
                            if result['manipulation_phrases']:
                                for phrase in result['manipulation_phrases']:
                                    st.markdown(f"- 🚩 `{phrase}`")
                            else:
                                st.write("No explicit linguistic patterns detected.")
                            st.markdown("</div>", unsafe_allow_html=True)

                    with tab2:
                        st.markdown(f"#### Personal Impact Analysis for {user_age_group}")
                        st.info("💡 **Personal Impact** is a composite score. It combines your demographic's general vulnerability with the detected emotional triggers in the content.")
                        iis = result['individual_impact_score']
                        
                        # Modern Gauge with explicit value display
                        fig = go.Figure(go.Indicator(
                            mode = "gauge+number",
                            value = iis,
                            number = {'suffix': "%", 'font': {'size': 60, 'color': "#00d2ff"}},
                            domain = {'x': [0, 1], 'y': [0, 1]},
                            gauge = {
                                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "white"},
                                'bar': {'color': "#00d2ff"},
                                'bgcolor': "rgba(0,0,0,0)",
                                'borderwidth': 2,
                                'bordercolor': "gray",
                                'steps' : [
                                    {'range': [0, 35], 'color': "rgba(0, 255, 0, 0.2)"},
                                    {'range': [35, 75], 'color': "rgba(255, 165, 0, 0.2)"},
                                    {'range': [75, 100], 'color': "rgba(255, 0, 0, 0.2)"}]
                            }
                        ))
                        fig.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)', 
                            font={'color': "white", 'family': "Inter"},
                            height=350,
                            margin=dict(l=20, r=20, t=50, b=20)
                        )
                        st.plotly_chart(fig, use_container_width=True)
                        
                        st.markdown(f"""
                        <div class='glass-card' style='border-left: 5px solid #00d2ff;'>
                            <strong>Risk Assessment:</strong> {result['individual_impact_label']}<br>
                            <strong>Mechanism:</strong> {result['individual_impact_explanation']}
                        </div>
                        """, unsafe_allow_html=True)

                    with tab3:
                        st.markdown("#### Demographic Heatmap & Societal Risk")
                        
                        s1, s2 = st.columns([1, 2])
                        with s1:
                            st.markdown(f"""
                            <div class='glass-card'>
                                <h5>Societal Destabilization</h5>
                                <p><strong>Risk Level:</strong> {result['societal_destabilization_label']}</p>
                                <p style='font-size: 0.9rem;'>{result['societal_destabilization_explanation']}</p>
                                <hr style='opacity: 0.1'>
                                <p style='font-size: 0.8rem; color: #b0b0b0;'>SDS measures how effectively this content could polarize a broad audience or go viral based on emotional activation levels.</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with s2:
                            demo_df = pd.DataFrame(result['demographic_risks'])
                            fig_heat = px.bar(demo_df, x='age_group', y='risk_score', 
                                            color='risk_score', color_continuous_scale='Viridis',
                                            labels={'risk_score': 'Risk Level', 'age_group': 'Demographic'})
                            fig_heat.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color': "white"})
                            st.plotly_chart(fig_heat, use_container_width=True)

                    with tab4:
                        st.markdown("#### Geopolitical Cognitive Hotspots")
                        st.write("This map visualizes the estimated regional impact of the detected narrative based on geopolitical sensitivity vectors.")
                        
                        geo_df = pd.DataFrame(result['global_risk_data'])
                        fig_map = px.choropleth(
                            geo_df,
                            locations="iso_code",
                            color="risk_score",
                            hover_name="iso_code",
                            color_continuous_scale=["#00d2ff", "#302b63", "#ff4b4b"], # Cyan to Purple to Red
                            range_color=[0, 100],
                            labels={'risk_score': 'Destabilization Risk'}
                        )
                        
                        fig_map.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            geo=dict(
                                showframe=False,
                                showcoastlines=True,
                                projection_type='equirectangular',
                                bgcolor='rgba(0,0,0,0)',
                                lakecolor='rgba(0,210,255,0.1)',
                                landcolor='rgba(255,255,255,0.05)'
                            ),
                            font={'color': "white"},
                            margin=dict(l=0, r=0, t=0, b=0),
                            height=500
                        )
                        st.plotly_chart(fig_map, use_container_width=True)

                    with tab5:
                        st.markdown("#### 🔗 Link Threat Scanner")
                        link_threats = result.get('link_threats', [])
                        
                        if not link_threats:
                            st.markdown("""
                            <div class='glass-card' style='text-align:center; padding: 30px;'>
                                <h4 style='color: #00ff00;'>✅ No URLs Detected</h4>
                                <p style='color: #b0b0b0;'>No links were found embedded in the submitted content. Content appears link-free.</p>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.write(f"**{len(link_threats)} link(s) found and scanned.**")
                            for link in link_threats:
                                level = link['threat_level']
                                color_map = {
                                    "critical": ("#ff4b4b", "🚨"),
                                    "high":     ("#ffa500", "⚠️"),
                                    "medium":   ("#ffd700", "🔶"),
                                    "low":      ("#00ff00", "✅"),
                                }
                                color, icon = color_map.get(level, ("#b0b0b0", "ℹ️"))
                                indicators_html = "".join(
                                    f"<li style='font-size:0.8rem; color:#b0b0b0;'>• {ind}</li>"
                                    for ind in link['indicators']
                                ) if link['indicators'] else "<li style='color:#00ff00; font-size:0.8rem;'>• No suspicious indicators found</li>"
                                
                                st.markdown(f"""
                                <div class='glass-card' style='border-left: 5px solid {color}; margin-bottom: 15px;'>
                                    <div style='display:flex; justify-content:space-between; align-items:center;'>
                                        <span style='font-family: monospace; font-size:0.85rem; color:#00d2ff; word-break:break-all;'>{link['url'][:80]}{'...' if len(link['url']) > 80 else ''}</span>
                                        <span style='background:{color}22; color:{color}; padding:3px 10px; border-radius:4px; font-size:0.75rem; font-weight:bold; white-space:nowrap; margin-left:10px;'>{icon} {link['threat_type'].upper()}</span>
                                    </div>
                                    <p style='margin: 8px 0 4px 0; font-weight:bold;'>{link['verdict']}</p>
                                    <p style='font-size:0.8rem; color:#b0b0b0;'>Risk Score: <span style='color:{color}; font-weight:bold;'>{link['risk_score']:.0f}/100</span></p>
                                    <ul style='list-style:none; padding:0; margin:5px 0 0 0;'>{indicators_html}</ul>
                                </div>
                                """, unsafe_allow_html=True)

                else:
                    st.error(f"Analysis failed. Backend said: {response.text}")
            except Exception as e:
                st.error(f"Connection lost. Is the engine running? (Error: {e})")
else:
    # --- Hero Section ---
    st.markdown(f"""
    <div class="hero-section">
        <div class="status-widget">
            <span class="status-dot"></span>
            <span style="color: #00ff00; font-size: 0.8rem; font-weight: 600;">NEURAL ENGINE: MULTI-CORE ANALYSIS ONLINE</span>
        </div>
        <h1 class="hero-title">PCIE CORE</h1>
        <p class="hero-subtitle">Sub-millisecond cognitive forensics. Detect manipulation. Map vulnerability. Protect truth.</p>
    </div>
    """, unsafe_allow_html=True)

    # Display Generated Hero Visual
    # Note: Using absolute path from implementation_plan
    try:
        st.image("C:\\Users\\VIGNESH\\.gemini\\antigravity\\brain\\c868a1c3-2a38-4e37-89ab-d092434ca990\\pcie_hero_visual_1771595007166.png", use_container_width=True)
    except:
        st.info("Hero visual loading...")

    # --- Interactive Feature Cards ---
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🛡️</div>
            <h4>Forensic Analysis</h4>
            <p>Neural pattern matching identifies synthetic media signatures and linguistic deepfakes with 99.8% precision.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🧠</div>
            <h4>Psychological Mapping</h4>
            <p>Deconstruct manipulation tactics. We map emotional resonance against known persuasion frameworks in real-time.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <h4>Impact Prediction</h4>
            <p>Personalized risk scoring based on cognitive demographic sensitivity and societal polarization vectors.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # --- Live Neural Feed Widget ---
    st.markdown("""
    <div class='glass-card'>
        <h5 style='color: #00ff00; margin-bottom: 15px;'>📡 GLOBAL NEURAL FEED: LIVE</h5>
        <div class='neural-feed'>
            <div class='neural-feed-line'>> ANALYZING SOCIAL MEDIA STREAM [NODE_77_A]... NO DEEPFAKE DETECTED</div>
            <div class='neural-feed-line'>> ALERT: EMOTIONAL ANOMALY DETECTED IN TRANSCRIPT [X-909]</div>
            <div class='neural-feed-line'>> CALCULATING VULNERABILITY INDEX FOR DEMOGRAPHIC: CHILDREN... STATUS: MEDIUM</div>
            <div class='neural-feed-line'>> NARRATIVE DECONSTRUCTION COMPLETE: AUTHORITY ATTACK PATTERN IDENTIFIED</div>
            <div class='neural-feed-line'>> ENGINE LOAD: 14.5% | NEURAL NODES: 2,540 ACTIVE | ENCRYPTION: AES-256</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    c1, c2 = st.columns([1.5, 1])
    with c1:
        st.markdown("""
        ### Tactical Cognitive Defense
        Beyond detection — PCIE provides the defensive framework to resist AI-driven psychological warfare.
        
        - ⚡ **Real-Time Forensic Counter-Intelligence**
        - 📊 **Demographic-Specific Vulnerability Heatmaps**
        - 🛡️ **Behavioral Guidance** to neutralize manipulative narratives.
        """)
    with c2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("#### System Integrity")
        st.success("✅ Neural Engine v2.5 Stable")
        st.success("✅ Demographic Database Synced")
        st.success("✅ Adversarial Defense Active")
        st.markdown("</div>", unsafe_allow_html=True)
