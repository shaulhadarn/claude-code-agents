"""
Web UI for the Agent Orchestration Framework with public access.

This version includes configuration for public tunneling services.
"""

from flask import Flask, render_template, request, jsonify, session
import sys
import os
import uuid
from datetime import datetime
import threading
import time

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src import OrchestratorAgent, WorkerAgent, Task, TaskStatus, AgentState

app = Flask(__name__)
app.secret_key = 'agent-orchestration-secret-key-change-in-production'

# Global storage for orchestrators and workers
orchestrators = {}
available_workers = {}
task_history = {}

# Predefined work functions
def data_analysis_work(task):
    """Analyze data."""
    time.sleep(0.5)
    return {
        "type": "data_analysis",
        "records_processed": 1000,
        "insights": ["Pattern detected", "Anomaly found at position 42"],
        "status": "completed"
    }

def report_generation_work(task):
    """Generate reports."""
    time.sleep(0.5)
    return {
        "type": "report_generation",
        "pages": 10,
        "charts": 5,
        "format": "PDF",
        "status": "completed"
    }

def data_validation_work(task):
    """Validate data."""
    time.sleep(0.5)
    return {
        "type": "data_validation",
        "errors_found": 0,
        "warnings": 2,
        "status": "passed"
    }

def machine_learning_work(task):
    """Train ML models."""
    time.sleep(0.7)
    return {
        "type": "machine_learning",
        "model": "trained_model.pkl",
        "accuracy": 0.95,
        "epochs": 3,
        "status": "completed"
    }

def custom_work(task):
    """Custom work function."""
    time.sleep(0.3)
    return {
        "type": "custom",
        "message": f"Processed: {task.description}",
        "status": "completed"
    }

# Available work function templates
WORK_FUNCTIONS = {
    "data_analysis": {
        "name": "Data Analysis",
        "description": "Analyzes datasets and finds patterns",
        "function": data_analysis_work
    },
    "report_generation": {
        "name": "Report Generation",
        "description": "Generates comprehensive reports",
        "function": report_generation_work
    },
    "data_validation": {
        "name": "Data Validation",
        "description": "Validates data integrity and quality",
        "function": data_validation_work
    },
    "machine_learning": {
        "name": "Machine Learning",
        "description": "Trains and evaluates ML models",
        "function": machine_learning_work
    },
    "custom": {
        "name": "Custom Worker",
        "description": "Generic worker for custom tasks",
        "function": custom_work
    }
}


@app.route('/')
def index():
    """Main dashboard."""
    # Create serializable version of work functions (without the function objects)
    work_functions_display = {
        key: {"name": value["name"], "description": value["description"]}
        for key, value in WORK_FUNCTIONS.items()
    }
    return render_template('index.html',
                         work_functions=work_functions_display,
                         orchestrators=orchestrators,
                         workers=available_workers)


@app.route('/api/workers', methods=['GET'])
def get_workers():
    """Get all available workers."""
    workers_list = [
        {
            "id": worker.agent_id,
            "name": worker.name,
            "state": worker.state.value,
            "type": worker_type
        }
        for worker_type, worker_data in available_workers.items()
        for worker in [worker_data["worker"]]
    ]
    return jsonify(workers_list)


@app.route('/api/workers/create', methods=['POST'])
def create_worker():
    """Create a new worker agent."""
    data = request.json
    worker_type = data.get('type', 'custom')
    worker_name = data.get('name', f'Worker-{len(available_workers) + 1}')

    if worker_type not in WORK_FUNCTIONS:
        return jsonify({"error": "Invalid worker type"}), 400

    # Create worker
    worker_id = str(uuid.uuid4())[:8]
    worker = WorkerAgent(agent_id=worker_id, name=worker_name)
    worker.set_work_function(WORK_FUNCTIONS[worker_type]["function"])

    # Store worker
    worker_key = f"{worker_type}_{worker_id}"
    available_workers[worker_key] = {
        "worker": worker,
        "type": worker_type,
        "created_at": datetime.now().isoformat()
    }

    return jsonify({
        "id": worker.agent_id,
        "name": worker.name,
        "type": worker_type,
        "message": f"Worker '{worker_name}' created successfully"
    })


@app.route('/api/orchestrator/create', methods=['POST'])
def create_orchestrator():
    """Create a new orchestrator with selected workers."""
    data = request.json
    worker_ids = data.get('worker_ids', [])
    orchestrator_name = data.get('name', f'Orchestrator-{len(orchestrators) + 1}')

    if not worker_ids:
        return jsonify({"error": "No workers selected"}), 400

    # Create orchestrator
    orchestrator_id = str(uuid.uuid4())[:8]
    orchestrator = OrchestratorAgent(
        agent_id=orchestrator_id,
        name=orchestrator_name
    )

    # Add selected workers
    selected_workers = []
    for worker_key in available_workers:
        worker = available_workers[worker_key]["worker"]
        if worker.agent_id in worker_ids:
            orchestrator.add_worker(worker)
            selected_workers.append({
                "id": worker.agent_id,
                "name": worker.name
            })

    # Store orchestrator
    orchestrators[orchestrator_id] = {
        "orchestrator": orchestrator,
        "workers": selected_workers,
        "created_at": datetime.now().isoformat(),
        "tasks": []
    }

    return jsonify({
        "id": orchestrator_id,
        "name": orchestrator_name,
        "workers": selected_workers,
        "message": f"Orchestrator created with {len(selected_workers)} workers"
    })


@app.route('/api/orchestrator/<orchestrator_id>/task', methods=['POST'])
def assign_task(orchestrator_id):
    """Assign a task to the orchestrator."""
    if orchestrator_id not in orchestrators:
        return jsonify({"error": "Orchestrator not found"}), 404

    data = request.json
    task_description = data.get('description', 'Unnamed task')

    orchestrator_data = orchestrators[orchestrator_id]
    orchestrator = orchestrator_data["orchestrator"]

    # Create task
    task = Task(description=task_description)

    # Assign task
    orchestrator.assign_task(task)

    # Process messages in background
    def process_task():
        for _ in range(20):
            for worker_data in available_workers.values():
                worker = worker_data["worker"]
                if worker.has_messages():
                    message = worker.get_next_message()
                    if message:
                        worker.process_message(message)

            if orchestrator.has_messages():
                message = orchestrator.get_next_message()
                if message:
                    orchestrator.process_message(message)

            time.sleep(0.1)

    # Run in background
    thread = threading.Thread(target=process_task, daemon=True)
    thread.start()

    # Store task
    orchestrator_data["tasks"].append(task)

    return jsonify({
        "task_id": task.task_id,
        "description": task.description,
        "status": task.status.value,
        "message": "Task assigned and processing"
    })


@app.route('/api/orchestrator/<orchestrator_id>/tasks', methods=['GET'])
def get_tasks(orchestrator_id):
    """Get all tasks for an orchestrator."""
    if orchestrator_id not in orchestrators:
        return jsonify({"error": "Orchestrator not found"}), 404

    orchestrator_data = orchestrators[orchestrator_id]
    orchestrator = orchestrator_data["orchestrator"]

    tasks_list = [
        {
            "id": task.task_id,
            "description": task.description,
            "status": task.status.value,
            "assigned_to": task.assigned_to,
            "result": task.result,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "completed_at": task.completed_at.isoformat() if task.completed_at else None
        }
        for task in orchestrator.get_all_tasks()
    ]

    return jsonify(tasks_list)


@app.route('/api/orchestrators', methods=['GET'])
def get_orchestrators():
    """Get all orchestrators."""
    orchestrators_list = [
        {
            "id": orch_id,
            "name": data["orchestrator"].name,
            "workers": data["workers"],
            "task_count": len(data["orchestrator"].get_all_tasks()),
            "created_at": data["created_at"]
        }
        for orch_id, data in orchestrators.items()
    ]
    return jsonify(orchestrators_list)


@app.route('/api/reset', methods=['POST'])
def reset():
    """Reset all orchestrators and workers."""
    global orchestrators, available_workers, task_history
    orchestrators = {}
    available_workers = {}
    task_history = {}

    return jsonify({"message": "System reset successfully"})


def main():
    """Run the web UI."""
    print("\n" + "="*60)
    print("Agent Orchestration Framework - Web UI")
    print("="*60)
    print("\nStarting web server on 0.0.0.0:5000...")
    print("\nAccess the app:")
    print("  - Locally: http://localhost:5000")
    print("  - Network: http://0.0.0.0:5000")
    print("\nFor public access, use a tunneling service:")
    print("  - ngrok: https://ngrok.com/download")
    print("  - Cloudflare Tunnel: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/")
    print("  - localtunnel: npm install -g localtunnel")
    print("\nPress Ctrl+C to stop the server")
    print("="*60 + "\n")

    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)


if __name__ == '__main__':
    main()
