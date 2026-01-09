import os
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.llms.ollama import Ollama
from langchain_core.output_parsers import StrOutputParser
import streamlit as st

load_dotenv()

# LangSmith Tracking
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT")

# Defining the prompt template
input_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant. Please respond to the questions asked."),
        ("user", "Question:{question}")
    ]
)

# Defining the streamlit framework
st.title("LangChain demo with Llama3")
input_text = st.text_input("What question do you have in mind..?")

# Defining the LLM model
llm_model = Ollama(model="llama3")

# Defining the Output Parser
output_parser = StrOutputParser()

# Sending the prompt to the llm model
chain = input_prompt|llm_model|output_parser

# Displaying the model response
if input_text:
    model_response = chain.invoke({"question": input_text})
    st.text(model_response)
