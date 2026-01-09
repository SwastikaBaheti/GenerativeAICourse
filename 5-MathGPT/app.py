import streamlit as st
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain_classic.chains import LLMChain, LLMMathChain
from langchain_classic.agents import initialize_agent, AgentType, Tool  # Tool is used to create tools
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_classic.callbacks import StreamlitCallbackHandler

# Sidebar
groq_api_key = st.sidebar.text_input(label="Enter your Groq Api Key:", type="password")

# Main UI
st.title("Innovative Math and Data Search Assistant")
st.write('''
    Welcome to the "Math & Information Retrieval Assistant" - your go-to tool for solving math problems and accessing information from Wikipedia.
''')

if not groq_api_key:
    st.info("Please add your Groq API to continue.")
    st.stop()

# LLM Model
llm = ChatGroq(groq_api_key=groq_api_key, model_name="llama-3.3-70b-versatile", streaming=True)

# Initializing Wikipedia tool
wiki_wrapper = WikipediaAPIWrapper()
wiki_tool = Tool(
    name="Wikipedia Tool", 
    description="To search any information from Wikipedia", 
    func=wiki_wrapper.run
)

# Initialize Math tool
math_chain = LLMMathChain.from_llm(llm=llm)
calculator = Tool(
    name="Math tool",
    description="Helps in calculation",
    func=math_chain.run
)

# Prompt template
template = '''
    You are a agent tasked for solving users mathematical questions. Logically arrive at the solution and provide
    detailed explanation and display it point wise for the question asked below.
    Question: {question}
    Answer:
'''
prompt = PromptTemplate.from_template(template)

# Initializing Reasoning tool
chain = LLMChain(llm=llm, prompt=prompt)
reasoning_tool = Tool(
    name="Reasoning tool",
    description="Does the task of reasoning",
    func=chain.run
)

# Initializing the Agent
math_agent = initialize_agent(tools=[wiki_tool, calculator, reasoning_tool], 
                         llm=llm,
                         agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                         handling_parsing_error=True
                        )

# Session state
if "messages" not in st.session_state:
    st.session_state["messages"] = [{
        "role": "assistant", "content": "Hi! I am a chatbot who can answer all your maths question."
    }]

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

# Math query input    
math_question = st.text_area(label="Enter your question", placeholder="I have 5 bananas and 7 grapes. I eat 2 bananas and give away 3 grapes. Then I buy a dozen apples and 2 packs of blueberries. Each pack of blueberries contains 25 berries. How many total pieces of fruit do I have at the end?")

if st.button("Get Answer"):
    if math_question:
        with st.spinner(text="Loading the answer.."):
            st.session_state.messages.append([{
                "role": "user", "content": math_question
            }])
            st.chat_message("user").write(math_question)
            st_cb = StreamlitCallbackHandler(st.container(), expand_new_thoughts=False)
            answer = math_agent.run(st.session_state.messages, callbacks=[st_cb])

            st.session_state.messages.append([{
                "role": "assistant", "content": answer
            }])
            st.success(answer)
    else:
        st.warning("Please enter your question")