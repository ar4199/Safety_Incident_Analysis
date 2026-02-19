import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# 1. SETUP PAGE
st.set_page_config(page_title="HSE Incident Dashboard", layout="wide")
st.title("🚨 Industrial Safety Incident Analysis (Saudi Operations)")

# 2. GENERATE FAKE DATA (The "Data Analyst" Trick)
# We create 500 rows of data to simulate a real site log
def load_data():
    np.random.seed(42) # for consistent data
    n_rows = 500
    
    # Create Departments
    depts = ['Operations', 'Maintenance', 'Logistics', 'Administration']
    
    # Create Time of Day (0 to 23 hours)
    # We weight it so more accidents happen at night (22:00 - 06:00)
    times = np.random.randint(0, 24, n_rows)
    
    # Create Root Causes
    # If time is Night (22-6), 'Lighting' is more likely
    causes = []
    departments = []
    
    for t in times:
        if (t >= 22) or (t <= 5): # Night Shift
            causes.append(np.random.choice(['Lighting (Visibility)', 'Fatigue', 'Slip/Trip'], p=[0.7, 0.2, 0.1]))
            departments.append(np.random.choice(['Maintenance', 'Operations'], p=[0.8, 0.2])) # Mostly Maintenance
        else: # Day Shift
            causes.append(np.random.choice(['Equipment Failure', 'Human Error', 'Heat Stress'], p=[0.3, 0.4, 0.3]))
            departments.append(np.random.choice(depts))

    df = pd.DataFrame({
        'Incident_ID': range(1001, 1001 + n_rows),
        'Hour_of_Day': times,
        'Department': departments,
        'Root_Cause': causes,
        'Cost_USD': np.random.randint(500, 5000, n_rows) # Random cost per incident
    })
    
    # Label Shifts
    df['Shift'] = df['Hour_of_Day'].apply(lambda x: 'Night Shift' if (x >= 22 or x <= 5) else 'Day Shift')
    
    return df

df = load_data()

# 3. SIDEBAR FILTERS
st.sidebar.header("Filter Data")
selected_shift = st.sidebar.multiselect("Select Shift", df['Shift'].unique(), default=['Night Shift', 'Day Shift'])

if not selected_shift:
    st.warning("Select a shift to view data.")
    st.stop()

filtered_df = df[df['Shift'].isin(selected_shift)]

# 4. KEY METRICS ( The "Manager" View)
# 4. KEY METRICS ( The "Manager" View)
col1, col2, col3 = st.columns(3)

# Calculations
total_cost = filtered_df['Cost_USD'].sum()
incident_count = len(filtered_df)
top_cause = filtered_df['Root_Cause'].mode()[0]

# Establish a baseline budget to calculate the percentage
# Let's assume a Quarterly Safety & Maintenance Budget of $1,500,000
QUARTERLY_BUDGET = 1500000 
budget_burn_pct = (total_cost / QUARTERLY_BUDGET) * 100

# Display Metrics
col1.metric("Total Safety Incidents", incident_count)

# We use delta to show how much of the budget is being eaten. 
# delta_color="inverse" makes the number red, which is what we want for a loss.
col2.metric(
    label="Est. Financial Loss", 
    value=f"${total_cost:,.0f}", 
    delta=f"-{budget_burn_pct:.1f}% of Q1 Budget", 
    delta_color="inverse"
)

col3.metric("Primary Root Cause", top_cause)

st.divider()
# 5. THE CHARTS (The "Proof")

# Chart 1: Incidents by Department (Bar Chart)
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📍 Incidents by Department")
    fig_dept = px.bar(
        filtered_df['Department'].value_counts().reset_index(),
        x='Department', 
        y='count',
        color='Department',
        text_auto=True,
        title="Which team is most at risk?"
    )
    st.plotly_chart(fig_dept, use_container_width=True)

# Chart 2: Root Cause Analysis (Pie Chart)
with col_right:
    st.subheader("🔍 Root Cause Analysis")
    fig_cause = px.pie(
        filtered_df, 
        names='Root_Cause', 
        title="Why are accidents happening?",
        hole=0.4
    )
    st.plotly_chart(fig_cause, use_container_width=True)

# 6. THE INSIGHT (The "Value Add")
st.success("""
**💡 RECOMMENDATION:** The data clearly shows a spike in **Maintenance** incidents during the **Night Shift** primarily driven by **Lighting (Visibility)** issues. 
Allocating budget for portable LED towers in maintenance zones could reduce these incidents by an estimated **70%**.
""")