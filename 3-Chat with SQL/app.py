import streamlit as st
from pathlib import Path
from langchain_groq import ChatGroq
from langchain_classic.agents import create_sql_agent
from langchain_classic.agents import AgentType
from langchain_classic.callbacks import StreamlitCallbackHandler
from langchain_classic.sql_database import SQLDatabase
from langchain_classic.agents.agent_toolkits import SQLDatabaseToolkit
from sqlalchemy import create_engine
import sqlite3
import urllib.parse

st.title("LangChain: Chat with SQL Database")

INJECTION_WARNING = '''
    SQL Agent can be vulnerable to prompt injection.
'''

LOCAL_DB = "USE_LOCAL_DB"
MYSQL = "USE_MYSQL_DB"

## Sidebar
radio_opt = ["Use SQLite3 Database - Student.db",
    "Connect to your MYSQL Database"
]
selected_opt = st.sidebar.radio(label="Choose the DB with which you want to chat:", options=radio_opt)

if selected_opt == radio_opt[0]:
    # SQLite3
    db_uri = LOCAL_DB 
else:
    # Local SQL DB
    db_uri = MYSQL
    mysql_host = st.sidebar.text_input(label="Provide MYSQL Hostname:")
    mysql_user = st.sidebar.text_input(label="Provide MYSQL User:")
    mysql_pwd = st.sidebar.text_input(label="Provide MYSQL Passowrd:", type="password")
    mysql_db = st.sidebar.text_input(label="Provide MQSQL Database name:")

## GROQ API KEY
groq_api_key = st.sidebar.text_input("Enter your GROQ API Key:", type="password")

if not db_uri:
    st.info("Please enter the database information")

if not groq_api_key:
    st.info("Please add the GROQ API Key")

## Configuration
@st.cache_resource(ttl="2h") # Caching the credentials for 2 hours so as to connect with the DB easily
def configure_db(db_uri, mysql_host=None, mysql_user=None, mysql_pwd=None, mysql_db=None):
    if db_uri == LOCAL_DB:
        db_filepath = (Path(__file__).parent/"student.db").absolute()
        print(db_filepath)
        creator = lambda: sqlite3.connect(f'file:{db_filepath}?mode=ro', uri=True)
        return SQLDatabase(create_engine("sqlite:///", creator=creator))
    elif db_uri == MYSQL:
        if not(mysql_host and mysql_user and mysql_pwd and mysql_db):
            st.error("Please enter all the database information to proceed")
            st.stop()
        else:
            encoded_pwd = urllib.parse.quote(mysql_pwd)
            return SQLDatabase(create_engine(f"mysql+mysqlconnector://{mysql_user}:{encoded_pwd}@{mysql_host}/{mysql_db}"))
    
if db_uri == MYSQL:
    db = configure_db(db_uri, mysql_host, mysql_user, mysql_pwd, mysql_db)
else:
    db = configure_db(db_uri)

## SQL Agents and Toolkit
if db and groq_api_key:
    llm = ChatGroq(groq_api_key=groq_api_key, model_name="llama-3.3-70b-versatile", streaming=True)
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    sql_agent = create_sql_agent(llm=llm, toolkit=toolkit, agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True)

    # Session State
    if "messages" not in st.session_state or st.sidebar.button(label="Clear message history"):
        st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you?"}]
    
    for message in st.session_state.messages:
        st.chat_message(message["role"]).write(message["content"])

    user_query = st.chat_input(placeholder="Ask anything from the database")

    if user_query:
        st.session_state.messages.append({"role":"user", "content": user_query})
        st.chat_message("user").write(user_query)

        with st.chat_message("assistant"):
            st_cb = StreamlitCallbackHandler(st.container())    # Displaying thoughts
            response = sql_agent.run(user_query, callbacks=[st_cb])
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.write(response)
