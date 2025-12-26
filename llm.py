import os
import time
import pandas as pd
import plotly.express as px
from langchain.chat_models import init_chat_model
from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.utilities import SQLDatabase
from tenacity import retry, wait_fixed, stop_after_attempt
from dotenv import load_dotenv

load_dotenv()


os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

db = SQLDatabase.from_uri(f"postgresql://postgres:{os.getenv("DB_PASSWORD")}@localhost:5432/impact_db")
model = init_chat_model("google_genai:gemini-2.5-flash")

agent_executor = create_sql_agent(
    model, 
    db=db, 
    agent_type="tool-calling", 
    verbose=True
)

@retry(wait=wait_fixed(20), stop=stop_after_attempt(3))
def ask_business_intelligence(question):
    print(f"Analyzing: {question}...")
    return agent_executor.invoke({"input": question})

def process_and_plot(user_input):
    try:
        response = ask_business_intelligence(user_input)
        
        print(f"AI Answer: {response['output']}")

        data_to_plot = None
        if "intermediate_steps" in response:
            for step in reversed(response["intermediate_steps"]):
                action, observation = step
                if isinstance(observation, list) and len(observation) > 0:
                    data_to_plot = observation
                    break
        
        if data_to_plot:
            df = pd.DataFrame(data_to_plot)
            df.columns = ["Beneficiary", "Value"] if len(df.columns) == 2 else df.columns
            
            fig = px.bar(df, x="Beneficiary", y="Value", title=user_input, color="Value")
            fig.show()
        else:
            print("No numeric data found to plot.")

    except Exception as e:
        print(f"Error: {e}")
        