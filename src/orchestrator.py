"""
Orchestrator agent that manages and coordinates worker agents.
"""

from typing import List, Dict, Optional, Callable
import logging

from .agent import Agent, AgentState
from .message import Message, MessageType
from .task import Task, TaskStatus


class OrchestratorAgent(Agent):
    """
    Orchestrator agent that manages worker agents.

    The orchestrator:
    - Assigns tasks to worker agents
    - Monitors task progress
    - Reviews completed work
    - Provides clarification when workers need guidance
    - Aggregates results from multiple workers
    """

    def __init__(self, agent_id: str = "orchestrator", name: Optional[str] = None):
        """
        Initialize the orchestrator.

        Args:
            agent_id: Unique identifier for this agent
            name: Human-readable name for this agent
        """
        super().__init__(agent_id, name or "Orchestrator")
        self.workers: List[Agent] = []
        self.tasks: Dict[str, Task] = {}
        self.task_assignment: Dict[str, str] = {}  # task_id -> worker_id

        # Optional callback for custom work validation
        self.validation_callback: Optional[Callable[[Task], bool]] = None

    def add_worker(self, worker: Agent):
        """
        Add a worker agent under this orchestrator's management.

        Args:
            worker: The worker agent to add
        """
        self.workers.append(worker)
        self.connect(worker)
        worker.connect(self)
        self.logger.info(f"Added worker {worker.name} to orchestrator")

    def assign_task(self, task: Task, worker: Optional[Agent] = None):
        """
        Assign a task to a worker agent.

        Args:
            task: The task to assign
            worker: Specific worker to assign to, or None for automatic selection
        """
        if worker is None:
            worker = self._select_worker()

        if worker is None:
            self.logger.error("No available workers for task assignment")
            return

        task.assign(worker.agent_id)
        self.tasks[task.task_id] = task
        self.task_assignment[task.task_id] = worker.agent_id

        message = Message(
            type=MessageType.TASK_ASSIGNMENT,
            sender_id=self.agent_id,
            receiver_id=worker.agent_id,
            content=task,
            task_id=task.task_id
        )
        self.send_message(message)
        self.logger.info(f"Assigned task {task.task_id[:8]}... to {worker.name}")

    def _select_worker(self) -> Optional[Agent]:
        """
        Select an available worker for task assignment.

        Returns:
            An available worker agent, or None if none available
        """
        # Simple round-robin selection - choose idle or least busy worker
        for worker in self.workers:
            if worker.state == AgentState.IDLE:
                return worker

        # If no idle workers, return first one (simple strategy)
        return self.workers[0] if self.workers else None

    def process_message(self, message: Message):
        """
        Process messages from worker agents.

        Args:
            message: The message to process
        """
        if message.type == MessageType.TASK_RESULT:
            self._handle_task_result(message)
        elif message.type == MessageType.CLARIFICATION_REQUEST:
            self._handle_clarification_request(message)
        elif message.type == MessageType.STATUS_UPDATE:
            self._handle_status_update(message)
        elif message.type == MessageType.ERROR:
            self._handle_error(message)
        else:
            self.logger.warning(f"Unknown message type: {message.type}")

    def _handle_task_result(self, message: Message):
        """Handle a task result from a worker."""
        task = self.tasks.get(message.task_id)
        if not task:
            self.logger.error(f"Received result for unknown task {message.task_id}")
            return

        result = message.content
        task.complete(result)

        self.logger.info(f"Received result for task {task.task_id[:8]}... from {message.sender_id}")

        # Review the work
        is_valid = self._review_work(task)

        if is_valid:
            task.status = TaskStatus.REVIEWED
            self.logger.info(f"Task {task.task_id[:8]}... approved")
        else:
            self.logger.warning(f"Task {task.task_id[:8]}... needs revision")
            # Could send feedback back to worker here
            self._request_revision(task, message.sender_id)

    def _review_work(self, task: Task) -> bool:
        """
        Review completed work from a worker.

        Args:
            task: The completed task to review

        Returns:
            True if work is acceptable, False otherwise
        """
        if self.validation_callback:
            return self.validation_callback(task)

        # Default: accept all completed work
        # Override this method or set validation_callback for custom validation
        return True

    def _request_revision(self, task: Task, worker_id: str):
        """Request a worker to revise their work."""
        message = Message(
            type=MessageType.CLARIFICATION_RESPONSE,
            sender_id=self.agent_id,
            receiver_id=worker_id,
            content={
                "action": "revise",
                "feedback": "Work needs improvement",
                "original_result": task.result
            },
            task_id=task.task_id
        )
        self.send_message(message)
        task.status = TaskStatus.ASSIGNED  # Reset to assigned for rework

    def _handle_clarification_request(self, message: Message):
        """Handle a clarification request from a worker."""
        task = self.tasks.get(message.task_id)
        if not task:
            self.logger.error(f"Clarification request for unknown task {message.task_id}")
            return

        question = message.content.get("question")
        self.logger.info(f"Clarification request from {message.sender_id}: {question}")

        # Provide clarification
        clarification = self._provide_clarification(task, question)

        response = Message(
            type=MessageType.CLARIFICATION_RESPONSE,
            sender_id=self.agent_id,
            receiver_id=message.sender_id,
            content={"answer": clarification},
            task_id=message.task_id
        )
        self.send_message(response)

    def _provide_clarification(self, task: Task, question: str) -> str:
        """
        Provide clarification to a worker.

        Args:
            task: The task needing clarification
            question: The worker's question

        Returns:
            Clarification response
        """
        # Default implementation - override for custom clarification logic
        return f"Proceed with your best judgment on: {question}"

    def _handle_status_update(self, message: Message):
        """Handle a status update from a worker."""
        self.logger.info(f"Status update from {message.sender_id}: {message.content}")

    def _handle_error(self, message: Message):
        """Handle an error from a worker."""
        task = self.tasks.get(message.task_id)
        if task:
            task.fail(str(message.content))
        self.logger.error(f"Error from {message.sender_id}: {message.content}")

    def run(self):
        """Main execution loop for the orchestrator."""
        self.logger.info(f"Orchestrator {self.name} starting")
        self.state = AgentState.BUSY

        # Process messages as they arrive
        while self.state != AgentState.STOPPED:
            if self.has_messages():
                message = self.get_next_message()
                if message:
                    self.process_message(message)

    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get the status of a task."""
        task = self.tasks.get(task_id)
        return task.status if task else None

    def get_all_tasks(self) -> List[Task]:
        """Get all tasks managed by this orchestrator."""
        return list(self.tasks.values())

    def get_completed_tasks(self) -> List[Task]:
        """Get all completed and reviewed tasks."""
        return [
            task for task in self.tasks.values()
            if task.status in (TaskStatus.COMPLETED, TaskStatus.REVIEWED)
        ]
