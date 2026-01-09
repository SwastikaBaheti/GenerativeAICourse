# Assembling agents, tools and tasks for executing the entire project.

from crewai import Crew, Process
from agents import researcher, content_writer
from tasks import research_task, writting_task

# Creating the crew
crew = Crew(
    agents=[researcher, content_writer],
    tasks=[research_task, writting_task],
    process=Process.sequential, # So that agent execution happens one after the other
    memory=True,
    cache=True,
    max_rpm=100,
    share_crew=True
)

# Starting the task execution process with enhanced feedback
result = crew.kickoff(
    inputs={"topic": 'AI vs ML vs DL vs Data Science'}
)
print(result)