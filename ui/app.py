import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# Connect to the FastAPI Backend
API_URL = "http://127.0.0.1:8000"

# Configure the page
st.set_page_config(page_title="The Nexus | Tiara AI", page_icon="🧵", layout="wide")
st.title("The Nexus: Retail Intelligence")
st.markdown("Tiara Matching Center AI Assistant")

# Create two tabs: One for RAG, one for Forecasting
tab1, tab2 = st.tabs(["💬 Inventory Chat", "📈 Sales Forecast"])

# --- TAB 1: The RAG Chatbot ---
with tab1:
    st.header("Document Search & Inventory Queries")
    
    # Initialize chat history in Streamlit's session state
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display past chat messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input box
    if prompt := st.chat_input("Ask about invoices, GST numbers, or specific materials..."):
        # Add user question to UI
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Talk to the API
        with st.chat_message("assistant"):
            with st.spinner("Searching secure database..."):
                try:
                    response = requests.post(f"{API_URL}/chat", json={"question": prompt})
                    if response.status_code == 200:
                        answer = response.json()["answer"]
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                    else:
                        st.error(f"API Error: {response.text}")
                except Exception as e:
                    st.error("Could not connect to The Nexus API. Is the server running?")

# --- TAB 2: Facebook Prophet Forecasting ---
with tab2:
    st.header("Predictive Demand Forecasting")
    st.markdown("Powered by Facebook Prophet & Local Event Seasonality")
    
    # User controls how far ahead to predict
    days_to_predict = st.slider("Select Forecast Window (Days)", min_value=7, max_value=90, value=30)
    
    if st.button("Generate Forecast"):
        with st.spinner(f"Calculating {days_to_predict}-day mathematical forecast..."):
            try:
                res = requests.post(f"{API_URL}/forecast", json={"days_ahead": days_to_predict})
                if res.status_code == 200:
                    data = res.json()["forecast"]
                    df = pd.DataFrame(data)
                    
                    # Create a beautiful, interactive Plotly chart
                    fig = px.line(
                        df, 
                        x="date", 
                        y=["predicted_sales", "pessimistic_estimate", "optimistic_estimate"],
                        labels={"value": "Projected Sales (Rs.)", "date": "Date", "variable": "Forecast Type"},
                        title=f"Revenue Projection for Next {days_to_predict} Days",
                        color_discrete_sequence=["#1f77b4", "#d62728", "#2ca02c"] # Clean corporate colors
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Show the raw structured data below the chart
                    with st.expander("View Raw Data Table"):
                        st.dataframe(df)
                else:
                    st.error("API Error during forecasting.")
            except Exception as e:
                st.error("Could not connect to The Nexus API.")