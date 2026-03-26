"""
Deployment Stack module - uses a Stack (LIFO) for rollback management.
Each successful deployment is pushed. Emergency rollback pops the current version.
"""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class DeploymentVersion:
    """Represents a deployed version in production."""
    version: str
    job_name: str
    deployed_at: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))
    notes: str = ""

    def __repr__(self):
        return f"v{self.version} ({self.job_name})"


class DeploymentStack:
    """LIFO stack that tracks production deployments for rollback support."""

    def __init__(self):
        self._stack: list[DeploymentVersion] = []

    def push(self, version: DeploymentVersion):
        self._stack.append(version)

    def pop(self) -> DeploymentVersion | None:
        return self._stack.pop() if self._stack else None

    def peek(self) -> DeploymentVersion | None:
        return self._stack[-1] if self._stack else None

    def rollback(self) -> tuple[DeploymentVersion | None, DeploymentVersion | None]:
        """
        Removes the current (top) version and returns the previous one.
        Returns (removed_version, restored_version).
        """
        if len(self._stack) < 1:
            return None, None
        removed = self._stack.pop()
        restored = self._stack[-1] if self._stack else None
        return removed, restored

    def is_empty(self) -> bool:
        return len(self._stack) == 0

    def size(self) -> int:
        return len(self._stack)

    def get_all(self) -> list[DeploymentVersion]:
        return list(reversed(self._stack))  # most recent first
