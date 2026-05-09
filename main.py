import streamlit as st
# Define the pages
Simulation_Page = st.Page("project_app.py", title="Simulator")
report_page = st.Page("show_model_page.py", title="Model Documentation")


# Initialize navigation
pg = st.navigation([Simulation_Page, report_page])
pg.run()