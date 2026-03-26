"""
Execution Agents module - uses an array (list) to manage available runners.
"""


class Agent:
    """Represents a virtual execution server (runner)."""

    AVAILABLE = "disponible"
    BUSY = "ocupado"

    def __init__(self, name: str, os_type: str):
        self.name = name
        self.os_type = os_type
        self.status = self.AVAILABLE
        self.current_job = None

    def assign_job(self, job_name: str):
        self.status = self.BUSY
        self.current_job = job_name

    def release(self):
        self.status = self.AVAILABLE
        self.current_job = None

    def is_available(self) -> bool:
        return self.status == self.AVAILABLE

    def __repr__(self):
        return f"Agent({self.name}, {self.os_type}, {self.status})"


class AgentPool:
    """Manages a fixed array of execution agents."""

    def __init__(self):
        # Fixed array of 4 virtual servers
        self._agents: list[Agent] = [
            Agent("Runner-1", "Ubuntu"),
            Agent("Runner-2", "Windows"),
            Agent("Runner-3", "macOS"),
            Agent("Runner-4", "Alpine"),
        ]

    def get_all(self) -> list[Agent]:
        return self._agents

    def get_available_agent(self) -> Agent | None:
        for agent in self._agents:
            if agent.is_available():
                return agent
        return None

    def get_agent_by_name(self, name: str) -> Agent | None:
        for agent in self._agents:
            if agent.name == name:
                return agent
        return None

    def available_count(self) -> int:
        return sum(1 for a in self._agents if a.is_available())
