"""
Basic example demonstrating the agent orchestration framework.

This example shows:
1. Creating an orchestrator agent
2. Creating 3 worker agents
3. Assigning tasks to workers
4. Workers requesting clarification
5. Orchestrator reviewing work
"""

import sys
import os
import logging
import time

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src import OrchestratorAgent, WorkerAgent, Task, TaskStatus

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)


def data_analysis_work(task: Task):
    """Simulate data analysis work."""
    logging.info(f"  [Worker] Analyzing data: {task.description}")
    time.sleep(0.5)  # Simulate work
    return {
        "analysis": f"Analyzed {task.description}",
        "records_processed": 1000,
        "insights": ["Trend detected", "Anomaly at position 42"]
    }


def report_generation_work(task: Task):
    """Simulate report generation work."""
    logging.info(f"  [Worker] Generating report: {task.description}")
    time.sleep(0.5)  # Simulate work
    return {
        "report": f"Report for {task.description}",
        "pages": 10,
        "charts": 5
    }


def data_validation_work(task: Task):
    """Simulate data validation work."""
    logging.info(f"  [Worker] Validating data: {task.description}")
    time.sleep(0.5)  # Simulate work
    return {
        "validation": f"Validated {task.description}",
        "errors_found": 0,
        "warnings": 2,
        "status": "passed"
    }


def custom_validation(task: Task) -> bool:
    """Custom validation logic for the orchestrator."""
    if not task.result:
        return False

    # Check if result has expected structure
    if isinstance(task.result, dict):
        # Simple validation: just check that result is not empty
        return len(task.result) > 0

    return True


def custom_clarification(task: Task, question: str) -> str:
    """Provide custom clarification based on the question."""
    if "format" in question.lower():
        return "Use JSON format with keys: analysis, records_processed, insights"
    elif "validation" in question.lower():
        return "Check for data integrity, missing values, and outliers"
    elif "report" in question.lower():
        return "Include executive summary, detailed findings, and visualizations"
    else:
        return "Follow standard procedures and best practices"


def main():
    """Run the basic orchestration example."""
    print("\n" + "="*60)
    print("Agent Orchestration Framework - Basic Example")
    print("="*60 + "\n")

    # Create the orchestrator
    orchestrator = OrchestratorAgent(agent_id="orchestrator-1", name="Main Orchestrator")

    # Set custom validation and clarification
    orchestrator.validation_callback = custom_validation
    orchestrator._provide_clarification = lambda task, q: custom_clarification(task, q)

    # Create 3 worker agents with different specializations
    worker1 = WorkerAgent(agent_id="worker-1", name="Data Analyst")
    worker1.set_work_function(data_analysis_work)

    worker2 = WorkerAgent(agent_id="worker-2", name="Report Generator")
    worker2.set_work_function(report_generation_work)

    worker3 = WorkerAgent(agent_id="worker-3", name="Data Validator")
    worker3.set_work_function(data_validation_work)

    # Add workers to orchestrator
    orchestrator.add_worker(worker1)
    orchestrator.add_worker(worker2)
    orchestrator.add_worker(worker3)

    print("\n📋 Created orchestrator with 3 workers:")
    print(f"   - {worker1.name}")
    print(f"   - {worker2.name}")
    print(f"   - {worker3.name}")

    # Create tasks
    tasks = [
        Task(description="Analyze Q4 sales data"),
        Task(description="Generate monthly performance report"),
        Task(description="Validate customer database entries"),
    ]

    print(f"\n📝 Created {len(tasks)} tasks\n")

    # Assign tasks to workers
    print("🚀 Assigning tasks...\n")
    orchestrator.assign_task(tasks[0], worker1)
    orchestrator.assign_task(tasks[1], worker2)
    orchestrator.assign_task(tasks[2], worker3)

    # Process messages - simulate the execution
    print("⚙️  Processing tasks...\n")

    # Let workers process their tasks
    for _ in range(10):  # Process messages for a bit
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

    # Show results
    print("\n" + "="*60)
    print("Results Summary")
    print("="*60 + "\n")

    completed_tasks = orchestrator.get_completed_tasks()
    print(f"✅ Completed tasks: {len(completed_tasks)}/{len(tasks)}\n")

    for task in orchestrator.get_all_tasks():
        status_emoji = "✅" if task.status in (TaskStatus.COMPLETED, TaskStatus.REVIEWED) else "⏳"
        print(f"{status_emoji} Task: {task.description}")
        print(f"   Status: {task.status.value}")
        print(f"   Assigned to: {task.assigned_to}")
        if task.result:
            print(f"   Result: {task.result}")
        print()

    # Demonstrate clarification request
    print("\n" + "="*60)
    print("Demonstrating Clarification Request")
    print("="*60 + "\n")

    # Create a task that will need clarification
    clarification_task = Task(description="Process data with unknown format")

    # Create a worker that requests clarification
    def work_needing_clarification(task: Task):
        # This worker doesn't know the format, so it requests clarification
        # In a real scenario, the worker would detect this during execution
        logging.info(f"  [Worker] Need clarification for: {task.description}")
        # Simulate requesting clarification
        return {"status": "needs_clarification", "question": "What format should I use?"}

    worker4 = WorkerAgent(agent_id="worker-4", name="Clarification Demo Worker")
    worker4.set_work_function(work_needing_clarification)
    orchestrator.add_worker(worker4)

    print("📨 Worker requesting clarification about data format...")
    orchestrator.assign_task(clarification_task, worker4)

    # Process the clarification
    for _ in range(5):
        if worker4.has_messages():
            message = worker4.get_next_message()
            if message:
                worker4.process_message(message)

        if orchestrator.has_messages():
            message = orchestrator.get_next_message()
            if message:
                orchestrator.process_message(message)
        time.sleep(0.1)

    print("\n✨ Example completed!\n")


if __name__ == "__main__":
    main()
