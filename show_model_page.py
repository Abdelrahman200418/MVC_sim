import streamlit as st

st.set_page_config(page_title="Group 5 - Section 4", layout="wide")

st.title("🧪 Zero Liquid Discharge Systems")
st.markdown("### Process and Cost Modelling (Section 4)")

st.sidebar.header("Documentation")
page = st.sidebar.radio("Agenda : ",
                        ["4.1 Material Balance",
                         "4.2 Energy Balance",
                         "4.3 Evaporators and Preheaters Modelling",
                         "4.4 Compressor Types and Modelling",
                         "4.5 Cost Modelling",
                         "4.6 Model Assumptions"])

# ====================== 4.1 MATERIAL BALANCE ======================
if page == "4.1 Material Balance":
    st.header("4.1 Material Balance")
    st.markdown("""
    A single stage MVC system mainly consists of an evaporator/condenser and a compressor. 
    Material balance is performed on the heat exchanger (evaporator).
    """)

    st.subheader("Governing Equations")
    st.latex(r"\dot{m}_f = \dot{m}_d + \dot{m}_b \quad \text{(Overall balance)}")
    st.latex(r"\dot{m}_f x_f = \dot{m}_b x_b \quad \text{(Salt balance)}")
    st.latex(r"R = \frac{\dot{m}_d}{\dot{m}_f (1 - x_f)} = \frac{x_b - x_f}{x_b (1 - x_f)}")

    st.info("R represents the distillate water to feed water ratio (water recovery).")

# ====================== 4.2 ENERGY BALANCE ======================
elif page == "4.2 Energy Balance":
    st.header("4.2 Energy Balance")

    st.subheader("Main Equations")
    st.latex(r"\dot{m}_f h_f + \dot{W}_{comp} = \dot{m}_d h_d + \dot{m}_b h_b")
    st.latex(r"Q_e = \dot{m}_d \lambda + \dot{m}_f c_p (T_b - T_f)")

    st.subheader("Enthalpy Determination")
    st.markdown("""
    - Feed enthalpy: MIT seawater property correlations (function of T, P, salinity)
    - Vapor and distillate: Steam tables (pure water)
    - Product brine: Specific heat capacity of salts (NaCl assumed dominant)
    """)

# ====================== 4.3 EVAPORATORS & PREHEATERS ======================
elif page == "4.3 Evaporators and Preheaters Modelling":
    st.header("4.3 Evaporators and Preheaters Modelling")

    st.subheader("Preheater Thermal Load")
    st.latex(r"Q_h = \dot{m}_{f1} c_p (T_b - T_o) + \dot{m}_{f2} c_p (T_d - T_o)")

    st.subheader("Evaporator Thermal Load")
    st.latex(r"Q_e = \dot{m}_d \lambda + \dot{m}_f c_p (T_b - T_{feed})")

    st.subheader("Heat Transfer Area")
    st.latex(r"A_e = \frac{Q_e}{U \cdot LMTD}")
    st.latex(r"A_{ph} = \frac{Q_h}{U \cdot LMTD}")

    st.subheader("Heat Transfer Correlations")
    st.markdown("""
    **Evaporator (Ettouney et al., 1999):**
    - Overall heat transfer coefficient expressed as 3rd degree polynomial in temperature.

    **Preheaters (Plate type):**
    - Correlations based on Reynolds number, Prandtl number, and equivalent diameter.
    """)

# ====================== 4.4 COMPRESSOR MODELLING ======================
elif page == "4.4 Compressor Types and Modelling":
    st.header("4.4 Compressor Types and Modelling")

    st.subheader("Dry Compression")
    st.latex(r"T_2 = T_1 \left( \frac{P_2}{P_1} \right)^{\frac{\gamma-1}{\gamma}}")
    st.latex(
        r"W = \frac{\dot{m} R T_1}{\eta_{isen} \eta_{mech}} \left[ \left( \frac{P_2}{P_1} \right)^{\frac{\gamma-1}{\gamma}} - 1 \right]")

    st.subheader("Wet Compression")
    st.markdown("""
    - Higher isentropic efficiency compared to dry compression.
    - Water injection used to reduce power consumption.
    """)

# ====================== 4.5 COST MODELLING ======================
elif page == "4.5 Cost Modelling":
    st.header("4.5 Cost Modelling")

    st.subheader("Capital Costs")
    st.latex(r"CC_{ev/ph} = C_{unit} \cdot A \cdot F_m")
    st.markdown("""
    **Material Factors:**
    - Carbon Steel: 1.0  
    - Stainless Steel: 2.2 – 3.3  
    - Titanium: 6.3 – 11.4
    """)

    st.subheader("Economic Performance Metrics")
    st.latex(r"LCOW = \frac{ACC + AOC}{AWP}")
    st.latex(r"SEC = \frac{W_{comp} + W_{pumps}}{\text{Product flow rate}}")

    st.info(
        "Material factor increases linearly with brine salinity due to higher corrosion and scaling resistance requirements.")

# ====================== 4.6 MODEL ASSUMPTIONS ======================
else:
    st.header("4.6 Model Assumptions")

    assumptions = [
        "Process is modelled at steady state",
        "Vapor condenses and produces distillate at saturation temperature",
        "All vapor used in heating the feed is condensed",
        "Feed stream specific heat capacity does not depend on pressure",
        "Feed salinity is that of waste concentrated brine from a typical RO plant",
        "Entrainment is neglected",
        "Feed temperature is the annual mean surface temperature of Red Sea water",
        "Temperature increase using dry compression is between 1–4 °C",
        "Pipeline pressure drops are neglected",
        "No heat losses to the surroundings"
    ]

    for ass in assumptions:
        st.success(ass)

st.divider()
st.caption(
    "**Group 5 Project** — Abdelmoniem Tarek, Abdelrahman Ashraf, Baraah Emad El-Din, Montaha Fath-El Rahman, Ziad Ahmed Omran  \n"
    "Chemical Engineering Department, Faculty of Engineering, Cairo University | 2025/2026")