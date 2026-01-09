# In this file, we will define the tasks that needs to be performed by the agents.

from crewai import Task
from tools import youtube_channel_search_tool
from agents import researcher, content_writer

# 1. Research Task
research_task = Task(
    description=(
        'Identify the video on the topic {topic}.'
        'Get the detailed information about the video from the channel.'
    ),
    expected_output='A comprehensive 3 paragraphs long report of the video content based on the {topic}.',
    tools=[youtube_channel_search_tool],
    agent=researcher
)

# 2. Blog Writting Task
writting_task = Task(
    description=(
        'Get the information about the video on the topic {topic}.'
    ),
    expected_output='Summarize the information from the youtube channel video on the topic {topic} and create the content for the blog.',
    tools=[youtube_channel_search_tool],
    agent=content_writer,
    async_execution=False,
    output_file='new-blog-post.md'
)