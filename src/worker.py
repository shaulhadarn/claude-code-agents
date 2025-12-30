"""
Worker agent that executes tasks under orchestrator supervision.
"""

from typing import Optional, Callable, Any
import logging

from .agent import Agent, AgentState
from .message import Message, MessageType
from .task import Task, TaskStatus


class WorkerAgent(Agent):
    """
    Worker agent that executes tasks assigned by the orchestrator.

    Workers:
    - Receive task assignments from the orchestrator
    - Execute the work
    - Can request clarification when needed
    - Report results back to the orchestrator
    """

    def __init__(self, agent_id: str, name: Optional[str] = None):
        """
        Initialize a worker agent.

        Args:
            agent_id: Unique identifier for this agent
            name: Human-readable name for this agent
        """
        super().__init__(agent_id, name or f"Worker-{agent_id}")
        self.current_task: Optional[Task] = None
        self.completed_tasks: list[Task] = []

        # Callable that does the actual work - should be set by user
        self.work_function: Optional[Callable[[Task], Any]] = None

    def set_work_function(self, func: Callable[[Task], Any]):
        """
        Set the function this worker uses to execute tasks.

        Args:
            func: A function that takes a Task and returns a result
        """
        self.work_function = func

    def process_message(self, message: Message):
        """
        Process messages from the orchestrator.

        Args:
            message: The message to process
        """
        if message.type == MessageType.TASK_ASSIGNMENT:
            self._handle_task_assignment(message)
        elif message.type == MessageType.CLARIFICATION_RESPONSE:
            self._handle_clarification_response(message)
        else:
            self.logger.warning(f"Unknown message type: {message.type}")

    def _handle_task_assignment(self, message: Message):
        """Handle a new task assignment."""
        task: Task = message.content
        self.current_task = task
        task.start()

        self.logger.info(f"Received task assignment: {task.description}")

        # Execute the task
        self._execute_task(task)

    def _execute_task(self, task: Task):
        """
        Execute the assigned task.

        Args:
            task: The task to execute
        """
        self.state = AgentState.BUSY

        try:
            if self.work_function is None:
                # No work function defined, request clarification
                self._request_clarification(
                    task,
                    "No work function defined. How should I proceed with this task?"
                )
                return

            # Perform the actual work
            result = self.work_function(task)

            # Send result back to orchestrator
            self._send_result(task, result)

        except Exception as e:
            self.logger.error(f"Error executing task: {e}")
            self._send_error(task, str(e))

        finally:
            self.state = AgentState.IDLE

    def _send_result(self, task: Task, result: Any):
        """Send task result to the orchestrator."""
        message = Message(
            type=MessageType.TASK_RESULT,
            sender_id=self.agent_id,
            receiver_id=list(self.connections.keys())[0],  # Assume first connection is orchestrator
            content=result,
            task_id=task.task_id
        )
        self.send_message(message)
        self.completed_tasks.append(task)
        self.current_task = None
        self.logger.info(f"Sent result for task {task.task_id[:8]}...")

    def _send_error(self, task: Task, error: str):
        """Send error to the orchestrator."""
        message = Message(
            type=MessageType.ERROR,
            sender_id=self.agent_id,
            receiver_id=list(self.connections.keys())[0],
            content=error,
            task_id=task.task_id
        )
        self.send_message(message)
        self.current_task = None

    def _request_clarification(self, task: Task, question: str):
        """
        Request clarification from the orchestrator.

        Args:
            task: The task needing clarification
            question: The question to ask
        """
        task.request_clarification()
        self.state = AgentState.WAITING

        message = Message(
            type=MessageType.CLARIFICATION_REQUEST,
            sender_id=self.agent_id,
            receiver_id=list(self.connections.keys())[0],
            content={"question": question},
            task_id=task.task_id
        )
        self.send_message(message)
        self.logger.info(f"Requested clarification: {question}")

    def _handle_clarification_response(self, message: Message):
        """Handle clarification response from orchestrator."""
        answer = message.content.get("answer")
        self.logger.info(f"Received clarification: {answer}")

        if message.content.get("action") == "revise":
            # Re-execute the task with feedback
            if self.current_task or message.task_id in [t.task_id for t in self.completed_tasks]:
                # Find the task
                task = self.current_task
                if not task:
                    task = next(t for t in self.completed_tasks if t.task_id == message.task_id)

                self.logger.info(f"Revising task based on feedback")
                self._execute_task(task)
        else:
            # Continue with current task using the clarification
            self.state = AgentState.BUSY
            if self.current_task:
                self._execute_task(self.current_task)

    def send_status_update(self, status: str):
        """
        Send a status update to the orchestrator.

        Args:
            status: Status message to send
        """
        message = Message(
            type=MessageType.STATUS_UPDATE,
            sender_id=self.agent_id,
            receiver_id=list(self.connections.keys())[0],
            content=status,
            task_id=self.current_task.task_id if self.current_task else None
        )
        self.send_message(message)

    def run(self):
        """Main execution loop for the worker."""
        self.logger.info(f"Worker {self.name} starting")
        self.state = AgentState.IDLE

        # Process messages as they arrive
        while self.state != AgentState.STOPPED:
            if self.has_messages():
                message = self.get_next_message()
                if message:
                    self.process_message(message)
