# In this file, we will be creating our agents required for the project.

from crewai import Agent, LLM
from tools import youtube_channel_search_tool
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('GROQ_API_KEY')

# 1. Researcher: This agent is responsible for searching the youtube link corresponding to the user query
researcher = Agent(
    role='Researcher from YouTube videos',
    goal='Get the relevant video content for the topic {topic} from the YouTube channel',
    verbose=True,
    memory=True,
    backstory=(
        'Expert in understanding videos on AI, Data Science, Machine Learning and GenAI, and proving suggestions.'
    ),
    llm=LLM(model="groq/gemma2-9b-it", api_key=api_key),
    tools=[youtube_channel_search_tool],
    allow_delegation=True
)

# 2. Content Writter: This agent is responsible for writing the blog based on the content given to it
content_writer = Agent(
    role='Blog Content Writer',
    goal='Narrate compelling tech stories about the video on {topic} from YouTube channel',
    verbose=True,
    memory=True,
    backstory=(
        'With a flair for simplifying complex topics, you craft engaging narratives that captivate and educate, bringing new discoveries to light in an accessible manner.'
    ),
    llm=LLM(model="groq/gemma2-9b-it", api_key=api_key),
    tools=[youtube_channel_search_tool],
    allow_delegation=False
)