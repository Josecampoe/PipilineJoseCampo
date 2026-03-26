"""
Job Queue module - uses a Queue (FIFO) to receive compilation/build jobs.
"""
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Job:
    """Represents a build/compilation task submitted by a developer."""
    name: str
    developer: str
    repository: str
    submitted_at: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))
    status: str = "en espera"

    def __repr__(self):
        return f"Job({self.name}, {self.developer}, {self.status})"


class JobQueue:
    """FIFO queue that holds pending jobs waiting for an available agent."""

    def __init__(self):
        self._queue: deque[Job] = deque()

    def enqueue(self, job: Job):
        job.status = "en espera"
        self._queue.append(job)

    def dequeue(self) -> Job | None:
        if self._queue:
            job = self._queue.popleft()
            job.status = "en ejecución"
            return job
        return None

    def peek(self) -> Job | None:
        return self._queue[0] if self._queue else None

    def is_empty(self) -> bool:
        return len(self._queue) == 0

    def size(self) -> int:
        return len(self._queue)

    def get_all(self) -> list[Job]:
        return list(self._queue)
