"""
Task definitions and management.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Any, Optional, Dict
from datetime import datetime
import uuid


class TaskStatus(Enum):
    """Status of a task."""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    AWAITING_CLARIFICATION = "awaiting_clarification"
    COMPLETED = "completed"
    FAILED = "failed"
    REVIEWED = "reviewed"


@dataclass
class Task:
    """
    A task to be executed by a worker agent.

    Attributes:
        description: What the task is
        task_id: Unique identifier
        status: Current status of the task
        assigned_to: ID of the agent assigned to this task
        result: Result of the task execution
        metadata: Additional task metadata
        created_at: When the task was created
        completed_at: When the task was completed
    """
    description: str
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: TaskStatus = TaskStatus.PENDING
    assigned_to: Optional[str] = None
    result: Any = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

    def assign(self, agent_id: str):
        """Assign this task to an agent."""
        self.assigned_to = agent_id
        self.status = TaskStatus.ASSIGNED

    def start(self):
        """Mark task as in progress."""
        self.status = TaskStatus.IN_PROGRESS

    def complete(self, result: Any):
        """Mark task as completed with a result."""
        self.status = TaskStatus.COMPLETED
        self.result = result
        self.completed_at = datetime.now()

    def fail(self, error: str):
        """Mark task as failed with an error."""
        self.status = TaskStatus.FAILED
        self.result = {"error": error}
        self.completed_at = datetime.now()

    def request_clarification(self):
        """Mark task as awaiting clarification."""
        self.status = TaskStatus.AWAITING_CLARIFICATION

    def __repr__(self):
        return (f"Task(id={self.task_id[:8]}..., status={self.status.value}, "
                f"assigned_to={self.assigned_to})")
