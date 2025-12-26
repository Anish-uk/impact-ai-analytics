import streamlit as st
import pandas as pd
import plotly.express as px
from llm import agent_executor

st.set_page_config(page_title="Impact AI Dashboard", layout="wide")
st.title("📊 Impact Business Intelligence")

query = st.text_input("Ask a question about your data:", "Compare sales profit for all beneficiaries")

if st.button("Analyze"):
    with st.spinner("Gemini is thinking..."):
        response = agent_executor.invoke({"input": query})
        
        st.write("### Analysis")
        st.write(response["output"])
        
        if "intermediate_steps" in response:
            for step in reversed(response["intermediate_steps"]):
                if isinstance(step[1], list):
                    df = pd.DataFrame(step[1])
                    fig = px.bar(df, title="Data Visualization")
                    st.plotly_chart(fig)
                    break