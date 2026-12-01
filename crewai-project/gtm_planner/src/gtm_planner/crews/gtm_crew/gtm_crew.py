import os
from crewai import LLM, Agent, Crew, Process, Task
from crewai import LLM, Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from gtm_planner.tools.mcp_tools import save_citation, web_search
gemini_llm = LLM(model="gemini/gemini-3.5-flash", api_key=os.getenv("GEMINI_API_KEY"), temperature=0.3)


@CrewBase
class GtmCrew:
    """GTM planning crew with four agents"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def head_planner(self) -> Agent:
        return Agent(config=self.agents_config["head_planner"], llm=gemini_llm, verbose=True)

    @agent
    def research_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["research_agent"], llm=gemini_llm,
            tools=[web_search, save_citation],
            max_iter=6,
            verbose=True,
        )

    @agent
    def analyst_agent(self) -> Agent:
        return Agent(config=self.agents_config["analyst_agent"], llm=gemini_llm, verbose=True)

    @agent
    def strategy_agent(self) -> Agent:
        return Agent(config=self.agents_config["strategy_agent"], llm=gemini_llm, verbose=True)

    @task
    def planning_task(self) -> Task:
        return Task(config=self.tasks_config["planning_task"])

    @task
    def research_task(self) -> Task:
        return Task(config=self.tasks_config["research_task"])

    @task
    def analysis_task(self) -> Task:
        return Task(config=self.tasks_config["analysis_task"])

    @task
    def strategy_task(self) -> Task:
        return Task(
            config=self.tasks_config["strategy_task"],
            output_file="output/gtm_plan.md",
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )