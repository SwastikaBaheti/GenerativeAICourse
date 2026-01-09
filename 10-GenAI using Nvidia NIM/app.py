import os
import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_classic.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_nvidia_api_endpoints import NVIDIAEmbeddings, ChatNVIDIA
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain

# Loading the NVIDIA Api Key
load_dotenv()
os.environ["NVIDIA_API_KEY"] = os.getenv("NVIDIA_API_KEY")

# LLM Model
llm = ChatNVIDIA(model="meta/llama3-70b-instruct")

# Prompt
prompt_template = '''
    Answer the following question based on the context provided only.
    Please provide the most accurate response based on the question asked.
    <context>{context}</context>
    Question: {question}
'''
prompt = ChatPromptTemplate.from_template(template=prompt_template)

# Output Parser
output_parser = StrOutputParser()

def vector_embeddings():
    if "vectorstore" not in st.session_state:
        # Loading the document from PDF
        st.session_state.loader = PyPDFLoader(file_path="attention.pdf")
        loaded_doc = st.session_state.loader.load()
        st.session_state.text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        split_doc = st.session_state.text_splitters.split_documents(loaded_doc)
        st.session_state.embeddings = NVIDIAEmbeddings()
        st.session_state.vectorstore = FAISS.from_documents(documents=split_doc, embedding=st.session_state.embeddings)


# UI for the streamlit application
st.title("Nvidia NIM Demo")
user_query = st.text_input(label="Enter your question from documents")

if st.button("Get Response") and user_query:
    vector_embeddings()
    document_chain = create_stuff_documents_chain(llm=llm, prompt=prompt, output_parser=output_parser)
    retriever_chain = create_retrieval_chain(
        retriever=st.session_state.vectorstore.as_retriever(), 
        combine_docs_chain=document_chain
    )
    response = retriever_chain.invoke({"question": user_query})
    st.write(response['answer'])    # Displaying response from LLM model
    with st.expander("Relevant Context"):   # Displaying the content information
        for i,doc in enumerate(response['context']):
            st.write(doc.page_content)
            st.write('------------------')
    st.success("Done!")