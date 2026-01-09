# In this file, we will create the tools required by the agents to perform their task successfully.

from crewai_tools import YoutubeChannelSearchTool
from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# This tool helps in searching info/video for the given topic from the youtube channel mentioned
youtube_channel_search_tool = YoutubeChannelSearchTool(
    youtube_channel_handle='@krishnaik06',
    embedding_model=embeddings
)