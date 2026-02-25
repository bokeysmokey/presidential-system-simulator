import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# --- 1. SETUP & REAL-WORLD US DATA ---
us_data = {
    "AL": {"Pop": 5108000, "Ideo": 0.5}, "AK": {"Pop": 733000, "Ideo": 0.3},
    "AZ": {"Pop": 7431000, "Ideo": 0.0}, "AR": {"Pop": 3067000, "Ideo": 0.5},
    "CA": {"Pop": 38965000,"Ideo":-0.6}, "CO": {"Pop": 5877000, "Ideo": -0.2},
    "CT": {"Pop": 3617000, "Ideo":-0.3}, "DE": {"Pop": 1031000, "Ideo": -0.3},
    "FL": {"Pop": 22610000,"Ideo": 0.2}, "GA": {"Pop": 11029000,"Ideo": 0.0},
    "HI": {"Pop": 1435000, "Ideo":-0.6}, "ID": {"Pop": 1964000, "Ideo": 0.5},
    "IL": {"Pop": 12549000,"Ideo":-0.4}, "IN": {"Pop": 6862000, "Ideo": 0.3},
    "IA": {"Pop": 3207000, "Ideo": 0.2}, "KS": {"Pop": 2940000, "Ideo": 0.3},
    "KY": {"Pop": 4526000, "Ideo": 0.5}, "LA": {"Pop": 4573000, "Ideo": 0.4},
    "ME": {"Pop": 1395000, "Ideo":-0.2}, "MD": {"Pop": 6180000, "Ideo": -0.5},
    "MA": {"Pop": 7001000, "Ideo":-0.6}, "MI": {"Pop": 10037000,"Ideo": 0.0},
    "MN": {"Pop": 5737000, "Ideo":-0.1}, "MS": {"Pop": 2939000, "Ideo": 0.4},
    "MO": {"Pop": 6196000, "Ideo": 0.3}, "MT": {"Pop": 1132000, "Ideo": 0.4},
    "NE": {"Pop": 1978000, "Ideo": 0.4}, "NV": {"Pop": 3194000, "Ideo": 0.0},
    "NH": {"Pop": 1402000, "Ideo":-0.1}, "NJ": {"Pop": 9290000, "Ideo": -0.3},
    "NM": {"Pop": 2114000, "Ideo":-0.2}, "NY": {"Pop": 19571000,"Ideo": -0.5},
    "NC": {"Pop": 10835000,"Ideo": 0.1}, "ND": {"Pop": 783000,  "Ideo": 0.5},
    "OH": {"Pop": 11785000,"Ideo": 0.2}, "OK": {"Pop": 4053000, "Ideo": 0.6},
    "OR": {"Pop": 4233000, "Ideo":-0.3}, "PA": {"Pop": 12961000,"Ideo": 0.0},
    "RI": {"Pop": 1095000, "Ideo":-0.4}, "SC": {"Pop": 5373000, "Ideo": 0.3},
    "SD": {"Pop": 919000,  "Ideo": 0.5}, "TN": {"Pop": 7126000, "Ideo": 0.4},
    "TX": {"Pop": 30503000,"Ideo": 0.2}, "UT": {"Pop": 3417000, "Ideo": 0.4},
    "VT": {"Pop": 647000,  "Ideo":-0.6}, "VA": {"Pop": 8715000, "Ideo": -0.2},
    "WA": {"Pop": 7812000, "Ideo":-0.4}, "WV": {"Pop": 1770000, "Ideo": 0.6},
    "WI": {"Pop": 5910000, "Ideo": 0.0}, "WY": {"Pop": 584000,  "Ideo": 0.7},
    "DC": {"Pop": 678000,  "Ideo":-0.8}
}

df = pd.DataFrame.from_dict(us_data, orient='index').reset_index()
df.columns = ['State', 'Population', 'Ideology_Mean']

total_pop = df['Population'].sum()
df['Pop_Weight'] = df['Population'] / total_pop

# Swingness: 1.0 means perfect swing state (0.0 ideology), 0.0 means safe state
df['Swingness'] = 1 - np.abs(df['Ideology_Mean'])

# --- 2. CAMPAIGN AI: INCENTIVE CALCULATOR ---
def calculate_campaign_spend(df, system, method, fpv_ratio):
    spend = np.zeros(51)
    
    if system == "National Popular Vote":
        spend = df['Pop_Weight'].values
        
    elif system == "Electoral College":
        spend = df['Pop_Weight'].values * (df['Swingness'].values ** 5)
        
    elif system == "Federalist Popular Vote":
        national_weight = fpv_ratio / 100.0
        state_weight = 1.0 - national_weight
        
        marginal_yield = (national_weight * (1 / total_pop)) + \
                         (state_weight * (1 / df['Population'].values) * (1/51))
        
        spend = marginal_yield * df['Population'].values
        
    elif system == "Confederalist (1 State = 1 Vote)":
        spend = df['Swingness'].values ** 5

    # Voting Method Modifiers
    if method == "Plurality":
        spend = spend * (np.abs(df['Ideology_Mean'].values) + 0.5)
    elif method == "Approval":
        spend = spend * df['Swingness'].values
    elif method in ["Score (0-5)", "STAR", "Schulze (Condorcet)"]:
        spend = spend ** 0.5 

    # Normalize spend to 100%
    spend = np.nan_to_num(spend, nan=0.0)
    if np.sum(spend) > 0:
        spend = (spend / np.sum(spend)) * 100
    else:
        spend = np.ones(51) / 51 * 100
        
    return np.round(spend, 2)

# --- 3. STREAMLIT UI ---
st.set_page_config(layout="wide")
st.title("Electoral System Real-World Simulation")
st.markdown("Visualizing campaign resource allocation using actual US demographics and partisan leans.")

col1, col2 = st.columns([1, 3])

with col1:
    st.header("Parameters")
    system = st.selectbox("Electoral System", 
        ["National Popular Vote", "Electoral College", "Federalist Popular Vote", "Confederalist (1 State = 1 Vote)"])
    
    method = st.selectbox("Voting Method", 
        ["Plurality", "Approval", "Score (0-5)", "STAR", "Schulze (Condorcet)"])
    
    fpv_ratio = 50
    if system == "Federalist Popular Vote":
        fpv_ratio = st.slider("Federalist Ratio (% Population vs % States)", 
                              min_value=0, max_value=100, value=50, step=10)

with col2:
    df['Campaign_Spend_%'] = calculate_campaign_spend(df, system, method, fpv_ratio)
    
    fig = px.choropleth(df, 
                        locations='State', 
                        locationmode="USA-states", 
                        color='Campaign_Spend_%',
                        color_continuous_scale="Viridis", 
                        range_color=[0, 10], # THIS LOCKS THE COLOR SCALE UNIVERSALLY
                        scope="usa",
                        title=f"Campaign Spend: {system} via {method}",
                        hover_data=['Population', 'Ideology_Mean', 'Swingness'])
    
    fig.update_layout(margin={"r":0,"t":40,"l":0,"b":0})
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(df[['State', 'Population', 'Ideology_Mean', 'Swingness', 'Campaign_Spend_%']].sort_values(by='Campaign_Spend_%', ascending=False).head(10))