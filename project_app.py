import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import Model_Constants as md_const
import cost_model as md_cost
# --- PAGE CONFIG ---
st.set_page_config(page_title="Thermal Recovery Simulator", layout="wide")
st.title("♨️ Mechanical Vapor Recompression Simulator")
from io import BytesIO
import base64


# --- CORE CALCULATIONS (From your script) ---
Universal_Gas_Constant = 8.314
adiabatic_exponent = 1.4
boiling_temp = 70

def compressor_power(t_b , cr , eta_m , eta_t):
    return (adiabatic_exponent * Universal_Gas_Constant * t_b + 273)*(pow(cr , (adiabatic_exponent -1)/adiabatic_exponent) - 1)/(eta_t * eta_m * (adiabatic_exponent - 1))

def feed_cp(t, s):  # KJ/Kg
    A = 4206.8 - 6.6197 * s + (1.2288 * 10 ** -2) * s ** 2
    B = -1.1262 + 5.4178 * 10 ** -2 * s - (2.2719 * 10 ** -4) * s ** 2
    C = 1.2026 * 10 ** -2 - 5.3566 * 10 ** -4 * s - (1.8906 * 10 ** -6) * s ** 2
    D = 6.8777 * 10 ** -7 + 1.517 * 10 ** -6 * s - (4.4268 * 10 ** -9) * s ** 2
    Cp = (A + B * t + C * t ** 2 + D * t ** 3) * 10 ** -3
    return Cp


def feed_latent_heat(t):
    return 2589.583 + 0.9156 * t - 4.8343 * 10 ** -2 * t ** 2


def evaporation_sensible_heat(t_b, t_f, s):
    delta_t = t_b - t_f
    delta_t_2 = t_b ** 2 - t_f ** 2
    delta_t_3 = t_b ** 3 - t_f ** 3
    delta_t_4 = t_b ** 4 - t_f ** 4

    A = 4206.8 - 6.6197 * s + (1.2288 * 10 ** -2) * s ** 2
    B = -1.1262 + 5.4178 * 10 ** -2 * s - (2.2719 * 10 ** -4) * s ** 2
    C = 1.2026 * 10 ** -2 - 5.3566 * 10 ** -4 * s - (1.8906 * 10 ** -6) * s ** 2
    D = 6.8777 * 10 ** -7 + 1.517 * 10 ** -6 * s - (4.4268 * 10 ** -9) * s ** 2
    h = (A * delta_t + B * delta_t_2 / 2 + C * delta_t_3 / 3 + D * delta_t_4 / 4) * 10 ** -3
    return h

#----input Parameters top bar------
with st.container(border=True):
    col1, col2, col3 = st.columns(3 , gap = "medium")

    with col1:
        st.subheader("Feed Parameters")
        feed_temp = st.slider("Feed Temp (°C)", value=26)
        salinity = st.slider("Salinity (g/kg)", 0, 160, 70)
        Feed_flowrate = st.number_input("Feed Flowrate (Kg/h)", value=1000.0000)


    with col2:
        st.subheader("Compressor Parameters")
        comp_ratio = st.number_input("Compression Ratio", value=1.5)
        compressor_eta_m = st.slider("Mechanical Efficiency" , 0.01 , 1.0 , value=0.75)
        compressor_eta_t = st.slider("Thermal Efficiency", 0.01, 1.0, value=0.75)

    with col3:
        st.subheader("Evaporator Parameters")
        recovery_val = st.slider("Recovery", 0.0, 1.0, 0.5)
        U_coeff = st.number_input("Overall Heat Transfer Coefficient (KW / m2 . K)", value=2.0)
        material = st.selectbox(
            label="Construction Material",
            options=["Carbon Steel", "Aluminum", "Stainless Steel" , "Titanium"],
            index=0
        )

    st.subheader("Financial Parameters")
    int_rate = st.number_input("Percent interest rate", value=19.0)
    elec_cost = st.number_input("Electricity Cost ($ / KWh)", value=0.1)
    st.info("Evaporator Saturation temperature is assumed to be 70 degrees Celsius")


x_feed = salinity * 0.001
h_sensible = evaporation_sensible_heat(boiling_temp + 273, feed_temp + 273, salinity)
h_latent = feed_latent_heat(boiling_temp) * recovery_val * (1 - x_feed)
total_heat_per_kg_feed = h_sensible + h_latent
total_heat = total_heat_per_kg_feed *  Feed_flowrate / 3600 #KW
compressor_actual_power = compressor_power(boiling_temp , comp_ratio , compressor_eta_m , compressor_eta_t)
distillate_flowrate = Feed_flowrate * (1-x_feed) * recovery_val
brine_flowrate = Feed_flowrate - distillate_flowrate
x_brine = Feed_flowrate * x_feed / brine_flowrate
brine_salinity = x_brine * 1000000


# --- MAIN LAYOUT ---
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Process Flowsheet (Live P&ID)")
    with st.container(border = True):
        def render_pfd(s, feed_q, feed_t, total_q, dist_rate, brine_rate):
            svg_html = f"""
        <svg viewBox="0 0 900 900" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">
                        <path d="M0,0 L10,5 L0,10 Z" fill="#333" />
                    </marker>
                </defs>
    
                <text x="0" y="235" font-family="Arial" font-size="12" fill="#2980b9" font-weight="bold">Feed:{feed_t}°C</text>
                <text x="0" y="255" font-family="Arial" font-size="12" fill="#2980b9" font-weight="bold">{feed_q} Kg/h</text>
                <text x="0" y="275" font-family="Arial" font-size="12" fill="#2980b9" font-weight="bold">{s} PPM</text>
                <line x1="0" y1="300" x2="60" y2="300" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
    
                <polygon points="70,330 110,330 90,300" fill="none" stroke="#333" stroke-width="2"/>
                <circle cx="90" cy="300" r="25" fill="white" stroke="#333" stroke-width="2"/>
                <text x="75" y="350" font-family="Arial" font-size="11" font-weight="bold">P-101</text>
    
                <line x1="115" y1="300" x2="310" y2="300" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
    
                <circle cx="360" cy="300" r="50" fill="none" stroke="#333" stroke-width="3"/>
                <path d="M 310,300 L 335,275 L 385,325 L 410,300" fill="none" stroke="#333" stroke-width="3"/>
                <text x="345" y="370" font-family="Arial" font-size="11" font-weight="bold">E-101</text>
    
                <path d="M 360,250 L 360,100 L 415,100" fill="none" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
                <polygon points="420,60 420,140 480,120 480,80" fill="none" stroke="#333" stroke-width="2"/>
                <text x="430" y="50" font-family="Arial" font-size="11" font-weight="bold">K-101</text>
    
                <path d="M 480,100 L 550,100 L 550,300 L 410,300" fill="none" stroke="#c0392b" stroke-width="2" marker-end="url(#arrow)" />
                <text x="440" y="290" font-family="Arial" font-size="11" fill="#c0392b">Compressed Vapor</text>
    
                <path d="M 385,345 L 385,400 L 440,400" fill="none" stroke="#333" stroke-width="2"  />
    
                <polygon points="430,430 470,430 450,400" fill="none" stroke="#333" stroke-width="2"/>
                <circle cx="450" cy="400" r="25" fill="white" stroke="#333" stroke-width="2"/>
                <text x="435" y="450" font-family="Arial" font-size="11" font-weight="bold" fill="#333">P-102</text>
    
                <line x1="475" y1="400" x2="750" y2="400" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
                <text x="760" y="405" font-family="Arial" font-size="12" fill="#27ae60" font-weight="bold">Distillate: {dist_rate:.1f} kg/h</text>
    
                <path d="M 335,345 L 335,480 L 425,480" fill="none" stroke="#333" stroke-width="2" />
    
                <polygon points="430,510 470,510 450,480" fill="none" stroke="#333" stroke-width="2"/>
                <circle cx="450" cy="480" r="25" fill="white" stroke="#333" stroke-width="2"/>
                <text x="435" y="535" font-family="Arial" font-size="11" font-weight="bold" fill="#333">P-103</text>
    
                <line x1="475" y1="480" x2="750" y2="480" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
                <text x="760" y="485" font-family="Arial" font-size="12" fill="#8e44ad" font-weight="bold">Brine: {brine_rate:.1f} kg/h</text>
    
            </svg>
            """
            return st.components.v1.html(svg_html, height=410)
        # Implementation

        render_pfd(salinity * 1000, Feed_flowrate, feed_temp, total_heat * Feed_flowrate, distillate_flowrate,
                   brine_flowrate)

with col2:
    tab1,  tab3 = st.tabs(["Heat vs Recovery",  "Heat vs Salinity"])
    plt.style.use('ggplot')
    with tab1:
        # Plot 1: Heat vs Recovery
        fig1, ax1 = plt.subplots()
        r_range = np.arange(0.001, 1, 0.001)
        heat_rec = evaporation_sensible_heat(boiling_temp + 273, feed_temp + 273, salinity) + \
                   feed_latent_heat(boiling_temp) * r_range * (1 - x_feed)

        ax1.plot(r_range, heat_rec, color='blue')
        ax1.set_xlabel("Recovery")
        ax1.set_ylabel("Heat Required (KJ/Kg)")
        ax1.set_title("Heat vs Recovery")
        ax1.grid(True)
        st.pyplot(fig1)


    with tab3:
        # Plot 3: Heat vs Salinity
        fig3, ax3 = plt.subplots()
        s_range = np.arange(0, 161, 5)
        r_steps = [0.1, 0.3, 0.5, 0.7, 0.9]
        for r in r_steps:
            h_vals = [evaporation_sensible_heat(boiling_temp + 273, feed_temp + 273, s) +
                      feed_latent_heat(boiling_temp) * r * (1 - (s * 0.001)) for s in s_range]
            ax3.plot(s_range, h_vals, label=f"Rec={r}")

        ax3.set_xlabel("Salinity (g/kg)")
        ax3.set_ylabel("Heat Required (KJ/Kg)")
        ax3.set_title("Heat vs Salinity")
        ax3.legend()
        ax3.grid(True)
        st.pyplot(fig3)



#Streams_Results
with st.container(border = True):
    st.subheader("Material Streams Characteristics")
    st.write(
        pd.DataFrame(
            {
                "Feed Brine":{
                    "Mass flowrate (Kg/h)" : Feed_flowrate,
                    "Salinity (PPM) " : salinity * 1000,
                    "TDS mass fraction" : x_feed,
                    "Temperature (Degree Celsius)" : feed_temp,
                    "Specific heat Capacity at constant Pressure" : feed_cp(feed_temp , salinity),

                },
                "Distillate": {
                    "Mass flowrate (Kg/h)": distillate_flowrate,
                    "Salinity (PPM) ": 0,
                    "TDS mass fraction": 0,
                    "Temperature (Degree Celsius)": boiling_temp + 4,
                    "Specific heat Capacity at constant Pressure": 4.18,
                },
                "Product Concentrated Brine": {
                    "Mass flowrate (Kg/h)": brine_flowrate,
                    "Salinity (PPM) ": brine_salinity,
                    "TDS mass fraction": x_brine,
                    "Temperature (Degree Celsius)": boiling_temp,
                    "Specific heat Capacity at constant Pressure": (0.024 * (70+273.15)) + 43.714,

                }
            }
        )
    )

#Equipment_Results
with st.container(border=True):
    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.subheader("Evaporator Characteristics")
        st.write(
            pd.DataFrame(
                {
                    "Evaporator Characteristics":{
                        "Material of Construction" : material,
                        "Overall heat transfer coefficient" : U_coeff,
                        "Heat Transfer Area (m2)" :total_heat / (U_coeff * 4),
                        "Evaporator Annualized Capital Cost ($/yr)" : md_cost.ACC_evaporator(total_heat / (U_coeff * 4) , material , int_rate , 10),
                    }
                }
            )
        )
    with col2:
        st.subheader("Compressor Characteristics")
        st.write(
            pd.DataFrame(
                {
                    "Compressor Characteristics":{
                        "Compression Ratio" : comp_ratio ,
                        "Mechanical Efficiency" :compressor_eta_m,
                        "Thermal Efficiency" : compressor_eta_t,
                        "Overall Efficiency" : compressor_eta_m * compressor_eta_t,
                        "Isentropic Power consumption (KW)" : compressor_power(boiling_temp , comp_ratio , compressor_eta_m , compressor_eta_t) * compressor_eta_m * compressor_eta_t * distillate_flowrate /(18*3600) ,
                        "Actual Power Consumption (KW)" : compressor_power(boiling_temp , comp_ratio , compressor_eta_m , compressor_eta_t) * distillate_flowrate /(18*3600) ,
                        "Compressor Capital Cost ($)" :md_cost.compressor_capital_cost(
                            distillate_flowrate/3600,
                            compressor_eta_m,
                            compressor_eta_t,
                            comp_ratio,
                        ),
                        "Compressor Annualized Capital Cost ($ / yr)" : md_cost.ACC_compressor(
                            distillate_flowrate/3600,
                            compressor_eta_m,
                            compressor_eta_t,
                            comp_ratio,
                            int_rate/100,
                            10

                        ),
                    }
                }
            )
        )


# ====================== EXPORT PDF FUNCTION ======================
def generate_pdf_report():
    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            h1 {{ color: #2E86C1; }}
            table {{ border-collapse: collapse; width: 100%; margin: 15px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            .header {{ text-align: center; margin-bottom: 30px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Mechanical Vapor Recompression (MVC) Report</h1>
            <p><strong>Generated on:</strong> {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}</p>
        </div>

        <h2>Input Parameters</h2>
        <table>
            <tr><th>Parameter</th><th>Value</th></tr>
            <tr><td>Feed Temperature</td><td>{feed_temp} °C</td></tr>
            <tr><td>Feed Salinity</td><td>{salinity} g/kg</td></tr>
            <tr><td>Feed Flowrate</td><td>{Feed_flowrate} kg/h</td></tr>
            <tr><td>Recovery</td><td>{recovery_val * 100:.1f}%</td></tr>
            <tr><td>Compression Ratio</td><td>{comp_ratio}</td></tr>
            <tr><td>Material</td><td>{material}</td></tr>
            <tr><td>Electricity Cost</td><td>${elec_cost}/kWh</td></tr>
        </table>

        <h2>Material Streams</h2>
        {pd.DataFrame({
        "Stream": ["Feed", "Distillate", "Brine"],
        "Mass Flow (kg/h)": [Feed_flowrate, distillate_flowrate, brine_flowrate],
        "Salinity (PPM)": [salinity * 1000, 0, brine_salinity],
        "Temperature (°C)": [feed_temp, boiling_temp + 4, boiling_temp]
    }).to_html(index=False)}

        <h2>Equipment Results</h2>
        <h3>Evaporator</h3>
        <p>Material: {material} | U = {U_coeff} kW/m²K | Area = {total_heat / (U_coeff * 4):.2f} m²</p>

        <h3>Compressor</h3>
        <p>Compression Ratio: {comp_ratio} | Actual Power: {compressor_actual_power:.2f} kW</p>

        <h2>Process Flowsheet</h2>
        <p><svg viewBox="0 0 900 900" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">
                        <path d="M0,0 L10,5 L0,10 Z" fill="#333" />
                    </marker>
                </defs>
    
                <text x="0" y="235" font-family="Arial" font-size="12" fill="#2980b9" font-weight="bold">Feed:{feed_temp}°C</text>
                <text x="0" y="255" font-family="Arial" font-size="12" fill="#2980b9" font-weight="bold">{Feed_flowrate} Kg/h</text>
                <text x="0" y="275" font-family="Arial" font-size="12" fill="#2980b9" font-weight="bold">{salinity} PPM</text>
                <line x1="0" y1="300" x2="60" y2="300" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
    
                <polygon points="70,330 110,330 90,300" fill="none" stroke="#333" stroke-width="2"/>
                <circle cx="90" cy="300" r="25" fill="white" stroke="#333" stroke-width="2"/>
                <text x="75" y="350" font-family="Arial" font-size="11" font-weight="bold">P-101</text>
    
                <line x1="115" y1="300" x2="310" y2="300" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
    
                <circle cx="360" cy="300" r="50" fill="none" stroke="#333" stroke-width="3"/>
                <path d="M 310,300 L 335,275 L 385,325 L 410,300" fill="none" stroke="#333" stroke-width="3"/>
                <text x="345" y="370" font-family="Arial" font-size="11" font-weight="bold">E-101</text>
    
                <path d="M 360,250 L 360,100 L 415,100" fill="none" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
                <polygon points="420,60 420,140 480,120 480,80" fill="none" stroke="#333" stroke-width="2"/>
                <text x="430" y="50" font-family="Arial" font-size="11" font-weight="bold">K-101</text>
    
                <path d="M 480,100 L 550,100 L 550,300 L 410,300" fill="none" stroke="#c0392b" stroke-width="2" marker-end="url(#arrow)" />
                <text x="440" y="290" font-family="Arial" font-size="11" fill="#c0392b">Compressed Vapor</text>
    
                <path d="M 385,345 L 385,400 L 440,400" fill="none" stroke="#333" stroke-width="2"  />
    
                <polygon points="430,430 470,430 450,400" fill="none" stroke="#333" stroke-width="2"/>
                <circle cx="450" cy="400" r="25" fill="white" stroke="#333" stroke-width="2"/>
                <text x="435" y="450" font-family="Arial" font-size="11" font-weight="bold" fill="#333">P-102</text>
    
                <line x1="475" y1="400" x2="750" y2="400" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
                <text x="760" y="405" font-family="Arial" font-size="12" fill="#27ae60" font-weight="bold">Distillate: {distillate_flowrate:.1f} kg/h</text>
    
                <path d="M 335,345 L 335,480 L 425,480" fill="none" stroke="#333" stroke-width="2" />
    
                <polygon points="430,510 470,510 450,480" fill="none" stroke="#333" stroke-width="2"/>
                <circle cx="450" cy="480" r="25" fill="white" stroke="#333" stroke-width="2"/>
                <text x="435" y="535" font-family="Arial" font-size="11" font-weight="bold" fill="#333">P-103</text>
    
                <line x1="475" y1="480" x2="750" y2="480" stroke="#333" stroke-width="2" marker-end="url(#arrow)" />
                <text x="760" y="485" font-family="Arial" font-size="12" fill="#8e44ad" font-weight="bold">Brine: {brine_flowrate:.1f} kg/h</text>
    
            </svg></p>

        <hr>
        <p style="text-align:center; color:#666;">
            Generated by Group 5 MVC ZLD Simulator
        </p>
    </body>
    </html>
    """
    return html


# ====================== EXPORT BUTTON ======================
col_export1, col_export2 = st.columns([1, 3])
with col_export1:
    if st.button("📄 Export Full Report as PDF", type="primary", use_container_width=True):
        html_content = generate_pdf_report()
        try:
            # Try weasyprint first (if installed)
            from weasyprint import HTML

            pdf_bytes = HTML(string=html_content).write_pdf()
            st.download_button(
                label="⬇️ Download PDF Report",
                data=pdf_bytes,
                file_name="MVC_ZLD_Report.pdf",
                mime="application/pdf"
            )
        except:
            # Fallback: Download HTML (User can Print to PDF)
            b64 = base64.b64encode(html_content.encode()).decode()
            href = f'data:text/html;base64,{b64}'
            st.markdown(f'<a href="{href}" download="MVC_ZLD_Report.html" target="_blank">'
                        f'⬇️ Download HTML Report (Print as PDF)</a>', unsafe_allow_html=True)
            st.info("📌 Open the HTML file and press **Ctrl + P** → Save as PDF")

# ====================== REST OF YOUR ORIGINAL CODE ======================
# [Paste all your existing code below this point - calculations, PFD, tables, plots, etc.]

# ... (Your original code continues here) ...