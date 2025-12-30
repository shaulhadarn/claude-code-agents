"""
Advanced example showing complex orchestration scenarios.

This example demonstrates:
1. Dynamic task creation based on results
2. Worker specialization and routing
3. Error handling and retry logic
4. Real-time status updates
"""

import sys
import os
import logging
import time
import random

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src import OrchestratorAgent, WorkerAgent, Task, TaskStatus, MessageType, Message

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)


class SmartOrchestrator(OrchestratorAgent):
    """Extended orchestrator with advanced capabilities."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.worker_specializations = {}
        self.retry_counts = {}

    def add_specialized_worker(self, worker: WorkerAgent, specialization: str):
        """Add a worker with a specific specialization."""
        self.add_worker(worker)
        self.worker_specializations[worker.agent_id] = specialization

    def assign_task(self, task: Task, worker: WorkerAgent = None):
        """Assign task to specialized worker if possible."""
        if worker is None and hasattr(task, 'metadata') and 'required_skill' in task.metadata:
            # Find worker with matching specialization
            required_skill = task.metadata['required_skill']
            for worker_id, specialization in self.worker_specializations.items():
                if specialization == required_skill:
                    worker = next(w for w in self.workers if w.agent_id == worker_id)
                    break

        super().assign_task(task, worker)

    def _handle_error(self, message: Message):
        """Handle errors with retry logic."""
        super()._handle_error(message)

        task = self.tasks.get(message.task_id)
        if not task:
            return

        # Retry logic
        retry_count = self.retry_counts.get(message.task_id, 0)
        if retry_count < 2:  # Max 2 retries
            self.retry_counts[message.task_id] = retry_count + 1
            self.logger.info(f"Retrying task {task.task_id[:8]}... (attempt {retry_count + 2})")

            # Reset task and reassign
            task.status = TaskStatus.PENDING
            self.assign_task(task)


def simulate_ml_training(task: Task):
    """Simulate machine learning model training."""
    logging.info(f"  [ML Worker] Training model: {task.description}")

    # Simulate training progress
    for epoch in range(3):
        time.sleep(0.3)
        logging.info(f"    Epoch {epoch + 1}/3 - Loss: {0.5 - epoch * 0.1:.3f}")

    return {
        "model": "trained_model.pkl",
        "accuracy": 0.95,
        "epochs": 3,
        "training_time": "0.9s"
    }


def simulate_data_preprocessing(task: Task):
    """Simulate data preprocessing."""
    logging.info(f"  [Data Worker] Preprocessing: {task.description}")

    time.sleep(0.4)

    # Sometimes fail to demonstrate error handling
    if random.random() < 0.2:
        raise Exception("Data corruption detected")

    return {
        "cleaned_records": 5000,
        "removed_duplicates": 150,
        "filled_missing": 300,
        "output_file": "cleaned_data.csv"
    }


def simulate_model_evaluation(task: Task):
    """Simulate model evaluation."""
    logging.info(f"  [Eval Worker] Evaluating: {task.description}")

    time.sleep(0.3)

    return {
        "metrics": {
            "accuracy": 0.95,
            "precision": 0.93,
            "recall": 0.94,
            "f1_score": 0.935
        },
        "confusion_matrix": [[450, 50], [30, 470]],
        "status": "passed"
    }


def main():
    """Run the advanced orchestration example."""
    print("\n" + "="*60)
    print("Agent Orchestration Framework - Advanced Example")
    print("="*60 + "\n")

    # Create smart orchestrator
    orchestrator = SmartOrchestrator(agent_id="smart-orchestrator", name="Smart Orchestrator")

    # Create specialized workers
    ml_worker = WorkerAgent(agent_id="ml-worker", name="ML Trainer")
    ml_worker.set_work_function(simulate_ml_training)

    data_worker = WorkerAgent(agent_id="data-worker", name="Data Preprocessor")
    data_worker.set_work_function(simulate_data_preprocessing)

    eval_worker = WorkerAgent(agent_id="eval-worker", name="Model Evaluator")
    eval_worker.set_work_function(simulate_model_evaluation)

    # Add workers with specializations
    orchestrator.add_specialized_worker(ml_worker, "machine_learning")
    orchestrator.add_specialized_worker(data_worker, "data_processing")
    orchestrator.add_specialized_worker(eval_worker, "evaluation")

    print("\n🎯 Created smart orchestrator with specialized workers:")
    print(f"   - {ml_worker.name} (machine_learning)")
    print(f"   - {data_worker.name} (data_processing)")
    print(f"   - {eval_worker.name} (evaluation)")

    # Create tasks with metadata for routing
    tasks = [
        Task(
            description="Preprocess customer dataset",
            metadata={"required_skill": "data_processing", "priority": "high"}
        ),
        Task(
            description="Train customer churn prediction model",
            metadata={"required_skill": "machine_learning", "priority": "high"}
        ),
        Task(
            description="Evaluate model performance",
            metadata={"required_skill": "evaluation", "priority": "medium"}
        ),
    ]

    print(f"\n📝 Created {len(tasks)} specialized tasks\n")

    # Assign tasks - orchestrator will route based on skills
    print("🚀 Assigning tasks to specialized workers...\n")
    for task in tasks:
        orchestrator.assign_task(task)

    # Process messages
    print("⚙️  Processing tasks...\n")

    for _ in range(20):
        for worker in orchestrator.workers:
            if worker.has_messages():
                message = worker.get_next_message()
                if message:
                    worker.process_message(message)

        if orchestrator.has_messages():
            message = orchestrator.get_next_message()
            if message:
                orchestrator.process_message(message)

        time.sleep(0.1)

    # Results
    print("\n" + "="*60)
    print("Execution Summary")
    print("="*60 + "\n")

    for task in orchestrator.get_all_tasks():
        status_emoji = "✅" if task.status in (TaskStatus.COMPLETED, TaskStatus.REVIEWED) else "❌"
        print(f"{status_emoji} {task.description}")
        print(f"   Assigned to: {task.assigned_to}")
        print(f"   Status: {task.status.value}")
        if task.result:
            print(f"   Result: {task.result}")
        print()

    print("\n✨ Advanced example completed!\n")


if __name__ == "__main__":
    main()
