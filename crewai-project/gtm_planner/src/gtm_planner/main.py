import time

from crewai.flow.flow import Flow, listen, start
from pydantic import BaseModel

from gtm_planner.crews.gtm_crew.gtm_crew import GtmCrew


class GtmState(BaseModel):
    brief: str = "Launch an AI note-taking app for college students in India"
    result: str = ""
    seconds: float = 0.0


class GtmFlow(Flow[GtmState]):
    @start()
    def run_crew(self):
        started = time.time()
        output = GtmCrew().crew().kickoff(inputs={"brief": self.state.brief})
        self.state.result = output.raw
        self.state.seconds = round(time.time() - started, 1)

    @listen(run_crew)
    def show_result(self):
        print("\n===== FINAL GTM PLAN =====\n")
        print(self.state.result)
        print(f"\nLatency: {self.state.seconds} seconds")


def kickoff():
    GtmFlow().kickoff()


def plot():
    GtmFlow().plot()


if __name__ == "__main__":
    kickoff()