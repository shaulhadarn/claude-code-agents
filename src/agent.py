"""
Base agent class for the orchestration framework.
"""

from enum import Enum
from typing import List, Optional, Dict
from queue import Queue
from datetime import datetime
import logging

from .message import Message, MessageType


class AgentState(Enum):
    """Possible states for an agent."""
    IDLE = "idle"
    BUSY = "busy"
    WAITING = "waiting"
    ERROR = "error"
    STOPPED = "stopped"


class Agent:
    """
    Base class for all agents in the orchestration framework.

    Agents can send and receive messages, maintain state, and process tasks.
    """

    def __init__(self, agent_id: str, name: Optional[str] = None):
        """
        Initialize an agent.

        Args:
            agent_id: Unique identifier for this agent
            name: Human-readable name for this agent
        """
        self.agent_id = agent_id
        self.name = name or agent_id
        self.state = AgentState.IDLE
        self.inbox: Queue[Message] = Queue()
        self.message_history: List[Message] = []
        self.logger = logging.getLogger(f"Agent.{self.name}")

        # Track connected agents for message routing
        self.connections: Dict[str, 'Agent'] = {}

    def connect(self, agent: 'Agent'):
        """
        Connect to another agent for message passing.

        Args:
            agent: The agent to connect to
        """
        self.connections[agent.agent_id] = agent
        self.logger.debug(f"Connected to agent {agent.name}")

    def send_message(self, message: Message):
        """
        Send a message to another agent.

        Args:
            message: The message to send
        """
        if message.receiver_id not in self.connections:
            self.logger.error(f"No connection to agent {message.receiver_id}")
            return

        receiver = self.connections[message.receiver_id]
        receiver.receive_message(message)
        self.message_history.append(message)
        self.logger.debug(f"Sent {message.type.value} to {receiver.name}")

    def receive_message(self, message: Message):
        """
        Receive a message from another agent.

        Args:
            message: The received message
        """
        self.inbox.put(message)
        self.message_history.append(message)
        self.logger.debug(f"Received {message.type.value} from {message.sender_id}")

    def has_messages(self) -> bool:
        """Check if there are messages in the inbox."""
        return not self.inbox.empty()

    def get_next_message(self) -> Optional[Message]:
        """Get the next message from the inbox."""
        if self.has_messages():
            return self.inbox.get()
        return None

    def process_message(self, message: Message):
        """
        Process a received message. Override in subclasses.

        Args:
            message: The message to process
        """
        raise NotImplementedError("Subclasses must implement process_message")

    def run(self):
        """
        Main execution loop for the agent. Override in subclasses.
        """
        raise NotImplementedError("Subclasses must implement run")

    def stop(self):
        """Stop the agent."""
        self.state = AgentState.STOPPED
        self.logger.info(f"Agent {self.name} stopped")

    def __repr__(self):
        return f"{self.__class__.__name__}(id={self.agent_id}, state={self.state.value})"
