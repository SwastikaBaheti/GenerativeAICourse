import streamlit as st
import validators
from langchain_community.document_loaders import UnstructuredURLLoader, YoutubeLoader
from youtube_transcript_api import YouTubeTranscriptApi
from langchain_classic.schema import Document 
from langchain_classic.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain_classic.chains.summarize import load_summarize_chain

# Sidebar UI
groq_api_key = st.sidebar.text_input(label="Enter your Groq Api Key:", type="password", value="")
if(groq_api_key):
    llm = ChatGroq(api_key=groq_api_key, model_name="llama-3.3-70b-versatile")

# Main UI
st.title("LangChain: Summarize text from YouTube or Website link")
web_url = st.text_input(label="Summarize URL:")

# Prompt Template
template = '''
    Provide a summary of the following content in 300 words.
    Content: {text}
'''
prompt = PromptTemplate.from_template(template=template)

if st.button(label="Summarize"):
    if not groq_api_key or not web_url:
        st.error("Please enter the mandatory fields")
    elif not validators.url(web_url):
        st.error("Please enter a valid URL to be summarized")
    else:
        try:
            with st.spinner("Waiting"):
                # Load data from the URL
                if "youtube.com" in web_url:
                    # Youtube URL
                    video_id = web_url.split("v=")[-1]
                    transcript = YouTubeTranscriptApi().fetch(video_id=video_id, languages=['en']).to_raw_data()
                    text = " ".join([entry['text'] for entry in transcript])
                    loaded_doc = [Document(page_content=text)]
                    # loader = YoutubeLoader.from_youtube_url(web_url, add_video_info=True)
                else:
                    # Web URL
                    loader = UnstructuredURLLoader(urls=[web_url], ssl_verify=False, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"})
                    loaded_doc = loader.load()

                # Text Spliting
                text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
                splitted_doc = text_splitter.split_documents(loaded_doc)

                # Setting up Text summarization chain
                chain = load_summarize_chain(llm=llm, chain_type='stuff', prompt=prompt, verbose=False)
                summarized_text = chain.run(splitted_doc)
                st.success(summarized_text)
        except Exception as e:
            st.exception(f'Exception: {e}')