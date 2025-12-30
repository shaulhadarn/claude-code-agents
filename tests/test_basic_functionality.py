"""
Basic functionality tests for the agent orchestration framework.
"""

import sys
import os
import unittest

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src import (
    Agent, AgentState,
    OrchestratorAgent,
    WorkerAgent,
    Task, TaskStatus,
    Message, MessageType
)


class TestMessageSystem(unittest.TestCase):
    """Test the message passing system."""

    def test_message_creation(self):
        """Test creating a message."""
        message = Message(
            type=MessageType.TASK_ASSIGNMENT,
            sender_id="agent1",
            receiver_id="agent2",
            content="test content"
        )
        self.assertEqual(message.type, MessageType.TASK_ASSIGNMENT)
        self.assertEqual(message.sender_id, "agent1")
        self.assertEqual(message.receiver_id, "agent2")
        self.assertIsNotNone(message.timestamp)


class TestTaskManagement(unittest.TestCase):
    """Test task management functionality."""

    def test_task_creation(self):
        """Test creating a task."""
        task = Task(description="Test task")
        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertIsNotNone(task.task_id)
        self.assertIsNone(task.assigned_to)

    def test_task_assignment(self):
        """Test assigning a task."""
        task = Task(description="Test task")
        task.assign("worker1")
        self.assertEqual(task.assigned_to, "worker1")
        self.assertEqual(task.status, TaskStatus.ASSIGNED)

    def test_task_completion(self):
        """Test completing a task."""
        task = Task(description="Test task")
        result = {"output": "completed"}
        task.complete(result)
        self.assertEqual(task.status, TaskStatus.COMPLETED)
        self.assertEqual(task.result, result)
        self.assertIsNotNone(task.completed_at)

    def test_task_failure(self):
        """Test task failure."""
        task = Task(description="Test task")
        task.fail("Error occurred")
        self.assertEqual(task.status, TaskStatus.FAILED)
        self.assertIn("error", task.result)


class TestAgentCommunication(unittest.TestCase):
    """Test inter-agent communication."""

    def test_agent_connection(self):
        """Test connecting two agents."""
        agent1 = OrchestratorAgent(agent_id="orchestrator")
        agent2 = WorkerAgent(agent_id="worker")

        agent1.connect(agent2)
        agent2.connect(agent1)

        self.assertIn("worker", agent1.connections)
        self.assertIn("orchestrator", agent2.connections)

    def test_message_sending(self):
        """Test sending messages between agents."""
        agent1 = OrchestratorAgent(agent_id="orchestrator")
        agent2 = WorkerAgent(agent_id="worker")

        agent1.connect(agent2)

        message = Message(
            type=MessageType.STATUS_UPDATE,
            sender_id="orchestrator",
            receiver_id="worker",
            content="test"
        )

        agent1.send_message(message)
        self.assertTrue(agent2.has_messages())

        received = agent2.get_next_message()
        self.assertIsNotNone(received)
        self.assertEqual(received.type, MessageType.STATUS_UPDATE)


class TestOrchestratorWorkerIntegration(unittest.TestCase):
    """Test orchestrator and worker integration."""

    def test_worker_addition(self):
        """Test adding workers to orchestrator."""
        orchestrator = OrchestratorAgent()
        worker = WorkerAgent(agent_id="worker1")

        orchestrator.add_worker(worker)
        self.assertEqual(len(orchestrator.workers), 1)
        self.assertIn("worker1", orchestrator.connections)

    def test_task_assignment_flow(self):
        """Test complete task assignment flow."""
        orchestrator = OrchestratorAgent()
        worker = WorkerAgent(agent_id="worker1")

        # Set up work function
        def simple_work(task):
            return {"status": "done"}

        worker.set_work_function(simple_work)
        orchestrator.add_worker(worker)

        # Create and assign task
        task = Task(description="Test task")
        orchestrator.assign_task(task, worker)

        # Verify task was assigned
        self.assertEqual(task.status, TaskStatus.ASSIGNED)
        self.assertEqual(task.assigned_to, "worker1")

        # Worker should have received message
        self.assertTrue(worker.has_messages())

        # Process the message
        message = worker.get_next_message()
        worker.process_message(message)

        # Orchestrator should receive result
        self.assertTrue(orchestrator.has_messages())

    def test_multiple_workers(self):
        """Test orchestrator with multiple workers."""
        orchestrator = OrchestratorAgent()

        worker1 = WorkerAgent(agent_id="worker1")
        worker2 = WorkerAgent(agent_id="worker2")
        worker3 = WorkerAgent(agent_id="worker3")

        orchestrator.add_worker(worker1)
        orchestrator.add_worker(worker2)
        orchestrator.add_worker(worker3)

        self.assertEqual(len(orchestrator.workers), 3)

    def test_task_tracking(self):
        """Test task tracking in orchestrator."""
        orchestrator = OrchestratorAgent()
        worker = WorkerAgent(agent_id="worker1")
        orchestrator.add_worker(worker)

        task1 = Task(description="Task 1")
        task2 = Task(description="Task 2")

        orchestrator.assign_task(task1, worker)
        orchestrator.assign_task(task2, worker)

        all_tasks = orchestrator.get_all_tasks()
        self.assertEqual(len(all_tasks), 2)


class TestWorkerAgent(unittest.TestCase):
    """Test worker agent functionality."""

    def test_worker_creation(self):
        """Test creating a worker."""
        worker = WorkerAgent(agent_id="test-worker")
        self.assertEqual(worker.agent_id, "test-worker")
        self.assertEqual(worker.state, AgentState.IDLE)

    def test_work_function_setting(self):
        """Test setting work function."""
        worker = WorkerAgent(agent_id="test-worker")

        def my_work(task):
            return "result"

        worker.set_work_function(my_work)
        self.assertIsNotNone(worker.work_function)


def run_tests():
    """Run all tests."""
    unittest.main()


if __name__ == "__main__":
    run_tests()
