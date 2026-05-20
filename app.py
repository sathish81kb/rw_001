import streamlit as st
import math
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page Configuration
st.set_page_config(
    page_title="Retaining Wall Design Calculator",
    page_icon="🧱",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #424242;
        border-bottom: 2px solid #1E88E5;
        padding-bottom: 0.5rem;
        margin-top: 2rem;
    }
    .result-box {
        background-color: #E3F2FD;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .safe {
        color: #2E7D32;
        font-weight: bold;
    }
    .unsafe {
        color: #C62828;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🧱 Retaining Wall Design Calculator</h1>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar for Input Data
st.sidebar.header("📝 INPUT PARAMETERS")

# Section 1: Soil Properties
st.sidebar.subheader("1. Soil Properties")
gamma_soil = st.sidebar.number_input("Density of soil (γe) [kN/m³]", value=18.0, min_value=10.0, max_value=25.0, step=0.5)
sbc = st.sidebar.number_input("SBC of soil (qa) [kN/m²]", value=200.0, min_value=50.0, max_value=500.0, step=10.0)
mu = st.sidebar.number_input("Coefficient of friction (μ)", value=0.5, min_value=0.3, max_value=0.8, step=0.05)
phi = st.sidebar.number_input("Angle of Repose (φ) [degrees]", value=30.0, min_value=20.0, max_value=45.0, step=1.0)
surcharge = st.sidebar.number_input("Surcharge Pressure (Ws) [kN/m²]", value=10.0, min_value=0.0, max_value=50.0, step=1.0)

# Section 2: Material Properties
st.sidebar.subheader("2. Material Properties")
fck = st.sidebar.selectbox("Grade of Concrete [N/mm²]", [20, 25, 30, 35, 40], index=1)
fy = st.sidebar.selectbox("Grade of Steel [N/mm²]", [415, 500, 550], index=1)
gamma_concrete = st.sidebar.number_input("Density of Concrete [kN/m³]", value=25.0, min_value=23.0, max_value=26.0, step=0.5)

# Section 3: Wall Geometry
st.sidebar.subheader("3. Wall Geometry")
depth_foundation = st.sidebar.number_input("Depth of foundation [m]", value=1.0, min_value=0.5, max_value=3.0, step=0.1)
depth_footing = st.sidebar.number_input("Depth of footing [m]", value=0.35, min_value=0.2, max_value=1.0, step=0.05)
height_embankment = st.sidebar.number_input("Height of embankment above GL [m]", value=3.3, min_value=1.0, max_value=10.0, step=0.1)
stem_thickness_bottom = st.sidebar.number_input("Stem thickness at bottom [m]", value=0.3, min_value=0.2, max_value=1.0, step=0.05)
stem_thickness_top = st.sidebar.number_input("Stem thickness at top [m]", value=0.3, min_value=0.15, max_value=1.0, step=0.05)
heel_length = st.sidebar.number_input("Length of heel [m]", value=1.7, min_value=0.5, max_value=5.0, step=0.1)
toe_length = st.sidebar.number_input("Length of toe [m]", value=0.7, min_value=0.3, max_value=3.0, step=0.1)

# ============= CALCULATIONS =============

def calculate_retaining_wall(gamma_soil, sbc, mu, phi, surcharge, fck, fy, gamma_concrete,
                             depth_foundation, depth_footing, height_embankment,
                             stem_thickness_bottom, stem_thickness_top, heel_length, toe_length):
    
    results = {}
    
    # Basic Geometry Calculations
    height_stem = height_embankment + depth_foundation - depth_footing
    total_height = height_embankment + depth_foundation
    base_length = heel_length + stem_thickness_bottom + toe_length
    toe_fill_height = depth_foundation - depth_footing
    
    results['geometry'] = {
        'height_stem': round(height_stem, 3),
        'total_height': round(total_height, 3),
        'base_length': round(base_length, 3),
        'toe_fill_height': round(toe_fill_height, 3)
    }
    
    # Earth Pressure Coefficient
    phi_rad = math.radians(phi)
    Ka = (1 - math.sin(phi_rad)) / (1 + math.sin(phi_rad))
    Kp = (1 + math.sin(phi_rad)) / (1 - math.sin(phi_rad))
    
    results['earth_pressure_coeff'] = {
        'Ka': round(Ka, 3),
        'Kp': round(Kp, 3)
    }
    
    # Lateral Earth Pressure Calculations
    lateral_pressure_base = Ka * gamma_soil * total_height
    lateral_pressure_stem = Ka * gamma_soil * height_stem
    
    # Earth forces
    Pa1 = 0.5 * Ka * gamma_soil * (total_height ** 2)  # Due to soil
    Mo1 = Pa1 * total_height / 3  # Moment due to soil
    
    Pa2 = Ka * surcharge * total_height  # Due to surcharge
    Mo2 = Pa2 * total_height / 2  # Moment due to surcharge
    
    total_overturning_moment = Mo1 + Mo2
    
    results['lateral_pressure'] = {
        'lateral_pressure_base': round(lateral_pressure_base, 2),
        'lateral_pressure_stem': round(lateral_pressure_stem, 2),
        'Pa1': round(Pa1, 2),
        'Mo1': round(Mo1, 3),
        'Pa2': round(Pa2, 2),
        'Mo2': round(Mo2, 3),
        'total_overturning_moment': round(total_overturning_moment, 2)
    }
    
    # Weight Calculations (moments about heel)
    # W1 - Stem wall (assuming uniform thickness for simplicity)
    W1 = stem_thickness_bottom * height_stem * gamma_concrete
    x1 = heel_length + stem_thickness_bottom / 2
    M1 = W1 * x1
    
    # W2 - Base slab
    W2 = base_length * depth_footing * gamma_concrete
    x2 = base_length / 2
    M2 = W2 * x2
    
    # W3 - Backfill on heel
    W3 = heel_length * height_stem * gamma_soil
    x3 = heel_length / 2
    M3 = W3 * x3
    
    # W4 - Toe fill
    W4 = toe_length * toe_fill_height * gamma_soil
    x4 = heel_length + stem_thickness_bottom + toe_length / 2
    M4 = W4 * x4
    
    total_weight = W1 + W2 + W3 + W4
    total_stabilising_moment = M1 + M2 + M3 + M4
    
    results['weights'] = {
        'W1': round(W1, 3), 'x1': round(x1, 3), 'M1': round(M1, 3),
        'W2': round(W2, 3), 'x2': round(x2, 3), 'M2': round(M2, 3),
        'W3': round(W3, 3), 'x3': round(x3, 3), 'M3': round(M3, 3),
        'W4': round(W4, 3), 'x4': round(x4, 3), 'M4': round(M4, 3),
        'total_weight': round(total_weight, 2),
        'total_stabilising_moment': round(total_stabilising_moment, 2)
    }
    
    # Overturning Check
    Xw = total_stabilising_moment / total_weight
    Mr = total_weight * (base_length - Xw)
    FOS_overturning = 0.9 * Mr / total_overturning_moment
    
    results['overturning'] = {
        'Xw': round(Xw, 3),
        'Mr': round(Mr, 3),
        'FOS_overturning': round(FOS_overturning, 3),
        'safe_overturning': FOS_overturning >= 1.5
    }
    
    # Sliding Check
    horizontal_force = Pa1 + Pa2
    resisting_force = mu * total_weight
    FOS_sliding = 0.9 * resisting_force / horizontal_force
    
    results['sliding'] = {
        'horizontal_force': round(horizontal_force, 2),
        'resisting_force': round(resisting_force, 2),
        'FOS_sliding': round(FOS_sliding, 3),
        'safe_sliding': FOS_sliding >= 1.5
    }
    
    # Soil Pressure at Footing Base
    Xw_net = (total_stabilising_moment - total_overturning_moment) / total_weight
    eccentricity = base_length / 2 - Xw_net
    
    Pmax = (total_weight / base_length) * (1 + 6 * eccentricity / base_length)
    Pmin = (total_weight / base_length) * (1 - 6 * eccentricity / base_length)
    
    results['soil_pressure'] = {
        'Xw_net': round(Xw_net, 3),
        'eccentricity': round(eccentricity, 3),
        'Pmax': round(Pmax, 2),
        'Pmin': round(Pmin, 2),
        'safe_bearing': Pmax <= sbc,
        'no_tension': Pmin >= 0
    }
    
    return results

# Run Calculations
results = calculate_retaining_wall(
    gamma_soil, sbc, mu, phi, surcharge, fck, fy, gamma_concrete,
    depth_foundation, depth_footing, height_embankment,
    stem_thickness_bottom, stem_thickness_top, heel_length, toe_length
)

# ============= DISPLAY RESULTS =============

# Create tabs for organized display
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📐 Geometry", "⚖️ Loads & Moments", "✅ Stability Checks", "📊 Soil Pressure", "📈 Visualization"])

with tab1:
    st.markdown('<h2 class="section-header">Wall Geometry</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Calculated Dimensions")
        geom = results['geometry']
        st.info(f"""
        - **Overall Height of Stem:** {geom['height_stem']} m
        - **Total Height (H):** {geom['total_height']} m
        - **Total Base Length (L):** {geom['base_length']} m
        - **Toe Fill Height:** {geom['toe_fill_height']} m
        """)
        
    with col2:
        st.markdown("#### Earth Pressure Coefficients")
        ep = results['earth_pressure_coeff']
        st.info(f"""
        - **Active Earth Pressure Coefficient (Ka):** {ep['Ka']}
        - **Passive Earth Pressure Coefficient (Kp):** {ep['Kp']}
        - **Formula:** Ka = (1-sinφ)/(1+sinφ)
        """)

with tab2:
    st.markdown('<h2 class="section-header">Lateral Earth Pressure & Weight Calculations</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Lateral Earth Pressure")
        lp = results['lateral_pressure']
        st.warning(f"""
        **Pressure at Base (due to soil):** {lp['lateral_pressure_base']} kN/m²
        
        **Earth Force due to Soil (Pa1):** {lp['Pa1']} kN/m  
        **Overturning Moment (Mo1):** {lp['Mo1']} kN·m
        
        **Earth Force due to Surcharge (Pa2):** {lp['Pa2']} kN/m  
        **Overturning Moment (Mo2):** {lp['Mo2']} kN·m
        
        **Total Overturning Moment (Mo):** {lp['total_overturning_moment']} kN·m
        """)
    
    with col2:
        st.markdown("#### Weight Components")
        w = results['weights']
        
        weight_data = pd.DataFrame({
            'Component': ['W1 (Stem)', 'W2 (Base Slab)', 'W3 (Backfill)', 'W4 (Toe Fill)', 'TOTAL'],
            'Weight (kN)': [w['W1'], w['W2'], w['W3'], w['W4'], w['total_weight']],
            'Distance from Heel (m)': [w['x1'], w['x2'], w['x3'], w['x4'], '-'],
            'Moment (kN·m)': [w['M1'], w['M2'], w['M3'], w['M4'], w['total_stabilising_moment']]
        })
        st.dataframe(weight_data, use_container_width=True)

with tab3:
    st.markdown('<h2 class="section-header">Stability Checks</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Overturning Check")
        ot = results['overturning']
        
        status_ot = "✅ SAFE" if ot['safe_overturning'] else "❌ UNSAFE"
        color_ot = "safe" if ot['safe_overturning'] else "unsafe"
        
        st.markdown(f"""
        <div class="result-box">
            <p><strong>Distance of vertical force from Heel (Xw):</strong> {ot['Xw']} m</p>
            <p><strong>Stabilising Moment at Toe (Mr):</strong> {ot['Mr']} kN·m</p>
            <p><strong>Factor of Safety (FOS):</strong> {ot['FOS_overturning']}</p>
            <p><strong>Required FOS:</strong> ≥ 1.5</p>
            <p class="{color_ot}"><strong>Status: {status_ot}</strong></p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("#### Sliding Check")
        sl = results['sliding']
        
        status_sl = "✅ SAFE" if sl['safe_sliding'] else "❌ UNSAFE"
        color_sl = "safe" if sl['safe_sliding'] else "unsafe"
        
        st.markdown(f"""
        <div class="result-box">
            <p><strong>Total Horizontal Force:</strong> {sl['horizontal_force']} kN</p>
            <p><strong>Resisting Force (μ × W):</strong> {sl['resisting_force']} kN</p>
            <p><strong>Factor of Safety (FOS):</strong> {sl['FOS_sliding']}</p>
            <p><strong>Required FOS:</strong> ≥ 1.5</p>
            <p class="{color_sl}"><strong>Status: {status_sl}</strong></p>
        </div>
        """, unsafe_allow_html=True)

with tab4:
    st.markdown('<h2 class="section-header">Soil Pressure at Footing Base</h2>', unsafe_allow_html=True)
    
    sp = results['soil_pressure']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Maximum Pressure (Pmax)", f"{sp['Pmax']} kN/m²", 
                  delta=f"{'< ' + str(sbc) + ' ✅' if sp['safe_bearing'] else '> ' + str(sbc) + ' ❌'}")
    
    with col2:
        st.metric("Minimum Pressure (Pmin)", f"{sp['Pmin']} kN/m²",
                  delta=f"{'> 0 ✅ No Tension' if sp['no_tension'] else '< 0 ❌ Tension!'}")
    
    with col3:
        st.metric("Eccentricity (e)", f"{sp['eccentricity']} m")
    
    # Pressure Distribution Diagram
    st.markdown("#### Pressure Distribution")
    
    fig_pressure = go.Figure()
    
    base_length = results['geometry']['base_length']
    
    fig_pressure.add_trace(go.Scatter(
        x=[0, base_length, base_length, 0, 0],
        y=[0, 0, -sp['Pmax'], -sp['Pmin'], 0],
        fill='toself',
        fillcolor='rgba(30, 136, 229, 0.3)',
        line=dict(color='#1E88E5', width=2),
        name='Pressure Distribution'
    ))
    
    fig_pressure.add_annotation(x=0, y=-sp['Pmin']/2, text=f"Pmin = {sp['Pmin']} kN/m²",
                                showarrow=True, arrowhead=2)
    fig_pressure.add_annotation(x=base_length, y=-sp['Pmax']/2, text=f"Pmax = {sp['Pmax']} kN/m²",
                                showarrow=True, arrowhead=2)
    
    fig_pressure.update_layout(
        title="Soil Pressure Distribution under Footing",
        xaxis_title="Base Length (m)",
        yaxis_title="Pressure (kN/m²)",
        showlegend=False,
        height=400
    )
    
    st.plotly_chart(fig_pressure, use_container_width=True)

with tab5:
    st.markdown('<h2 class="section-header">Wall Visualization</h2>', unsafe_allow_html=True)
    
    # Create wall cross-section visualization
    fig_wall = go.Figure()
    
    geom = results['geometry']
    H = geom['total_height']
    h_stem = geom['height_stem']
    L = geom['base_length']
    d_footing = depth_footing
    
    # Base slab
    fig_wall.add_trace(go.Scatter(
        x=[0, L, L, 0, 0],
        y=[0, 0, d_footing, d_footing, 0],
        fill='toself',
        fillcolor='rgba(158, 158, 158, 0.7)',
        line=dict(color='#424242', width=2),
        name='Base Slab'
    ))
    
    # Stem wall
    stem_x = [heel_length, heel_length + stem_thickness_bottom, 
              heel_length + stem_thickness_top, heel_length, heel_length]
    stem_y = [d_footing, d_footing, H, H, d_footing]
    
    fig_wall.add_trace(go.Scatter(
        x=stem_x,
        y=stem_y,
        fill='toself',
        fillcolor='rgba(158, 158, 158, 0.9)',
        line=dict(color='#424242', width=2),
        name='Stem Wall'
    ))
    
    # Backfill
    fig_wall.add_trace(go.Scatter(
        x=[0, heel_length, heel_length, 0, 0],
        y=[d_footing, d_footing, H, H, d_footing],
        fill='toself',
        fillcolor='rgba(139, 90, 43, 0.4)',
        line=dict(color='#8B5A2B', width=1, dash='dot'),
        name='Backfill'
    ))
    
    # Ground level line
    gl_height = d_footing + geom['toe_fill_height']
    fig_wall.add_trace(go.Scatter(
        x=[-0.5, L + 0.5],
        y=[gl_height, gl_height],
        mode='lines',
        line=dict(color='green', width=2, dash='dash'),
        name='Ground Level'
    ))
    
    # Dimensions
    fig_wall.add_annotation(x=L/2, y=-0.3, text=f"L = {L} m", showarrow=False, font=dict(size=12))
    fig_wall.add_annotation(x=-0.3, y=H/2, text=f"H = {H} m", showarrow=False, font=dict(size=12), textangle=-90)
    
    fig_wall.update_layout(
        title="Retaining Wall Cross-Section",
        xaxis_title="Width (m)",
        yaxis_title="Height (m)",
        showlegend=True,
        height=600,
        yaxis=dict(scaleanchor="x", scaleratio=1)
    )
    
    st.plotly_chart(fig_wall, use_container_width=True)
    
    # Summary Results
    st.markdown("### 📋 Design Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        ot_status = "🟢 SAFE" if results['overturning']['safe_overturning'] else "🔴 UNSAFE"
        st.markdown(f"""
        **Overturning Check**  
        FOS = {results['overturning']['FOS_overturning']}  
        Status: {ot_status}
        """)
    
    with col2:
        sl_status = "🟢 SAFE" if results['sliding']['safe_sliding'] else "🔴 UNSAFE"
        st.markdown(f"""
        **Sliding Check**  
        FOS = {results['sliding']['FOS_sliding']}  
        Status: {sl_status}
        """)
    
    with col3:
        bp_status = "🟢 SAFE" if results['soil_pressure']['safe_bearing'] and results['soil_pressure']['no_tension'] else "🔴 UNSAFE"
        st.markdown(f"""
        **Bearing Pressure Check**  
        Pmax = {results['soil_pressure']['Pmax']} kN/m²  
        Status: {bp_status}
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>🧱 Retaining Wall Design Calculator | Based on IS Codes</p>
    <p>Developed for Educational and Professional Use</p>
</div>
""", unsafe_allow_html=True)
