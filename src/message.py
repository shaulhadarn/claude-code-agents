"""
Message passing system for inter-agent communication.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Any, Optional
from datetime import datetime


class MessageType(Enum):
    """Types of messages that can be passed between agents."""
    TASK_ASSIGNMENT = "task_assignment"
    TASK_RESULT = "task_result"
    CLARIFICATION_REQUEST = "clarification_request"
    CLARIFICATION_RESPONSE = "clarification_response"
    STATUS_UPDATE = "status_update"
    ERROR = "error"


@dataclass
class Message:
    """
    A message passed between agents.

    Attributes:
        type: The type of message
        sender_id: ID of the agent sending the message
        receiver_id: ID of the agent receiving the message
        content: The message content/payload
        task_id: Optional task ID this message relates to
        timestamp: When the message was created
    """
    type: MessageType
    sender_id: str
    receiver_id: str
    content: Any
    task_id: Optional[str] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

    def __repr__(self):
        return (f"Message(type={self.type.value}, from={self.sender_id}, "
                f"to={self.receiver_id}, task_id={self.task_id})")
