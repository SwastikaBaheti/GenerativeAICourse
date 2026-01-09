import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from fastapi import FastAPI
from langserve import add_routes

load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT")

llm_model = ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=groq_api_key)
output_parser = StrOutputParser()
system_template = "Translate the following into {language}:"
input_prompt = ChatPromptTemplate.from_messages([
    ("system", system_template),
    ("user", "{input}")
])
chain = input_prompt|llm_model|output_parser

# App definition
app = FastAPI(
    title="LangChain Server",
    version="1.0",
    description="A simple API server using LangChain runnable interface"
)

# Adding routes
add_routes(app, chain, path="/chain")

if __name__=='__main__':
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)