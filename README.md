# Agent Orchestration Framework

A lightweight, flexible framework for orchestrating multiple AI agents in a hierarchical structure. The framework enables complex multi-agent workflows where an orchestrator manages worker agents, reviews their work, and provides guidance when needed.

## Features

- **Hierarchical Agent Architecture**: Clear separation between orchestrator and worker agents
- **Message-Passing System**: Robust inter-agent communication
- **Task Management**: Comprehensive task lifecycle tracking
- **Clarification Mechanism**: Workers can request guidance from the orchestrator
- **Work Review**: Orchestrator validates and reviews completed work
- **Extensible Design**: Easy to customize and extend for specific use cases
- **Web UI**: Interactive web interface for creating agents and managing orchestration

## Architecture

```
┌─────────────────────────────────────┐
│      Orchestrator Agent              │
│  - Assigns tasks                     │
│  - Reviews work                      │
│  - Provides clarification            │
│  - Manages workers                   │
└──────────┬───────────────────────────┘
           │
    ┌──────┴──────┬──────────────┐
    │             │              │
┌───▼────┐   ┌───▼────┐    ┌───▼────┐
│Worker 1│   │Worker 2│    │Worker 3│
│        │   │        │    │        │
│Execute │   │Execute │    │Execute │
│Tasks   │   │Tasks   │    │Tasks   │
└────────┘   └────────┘    └────────┘
```

## Core Components

### 1. Agent Base Class
The foundation for all agents in the system.

```python
from src import Agent, AgentState

class CustomAgent(Agent):
    def process_message(self, message):
        # Handle incoming messages
        pass

    def run(self):
        # Main execution loop
        pass
```

### 2. Orchestrator Agent
Manages worker agents and coordinates task execution.

```python
from src import OrchestratorAgent, Task

orchestrator = OrchestratorAgent(agent_id="orchestrator-1")

# Add workers
orchestrator.add_worker(worker1)
orchestrator.add_worker(worker2)
orchestrator.add_worker(worker3)

# Assign tasks
task = Task(description="Analyze data")
orchestrator.assign_task(task)
```

### 3. Worker Agent
Executes tasks assigned by the orchestrator.

```python
from src import WorkerAgent

def my_work_function(task):
    # Do the actual work
    return {"result": "completed"}

worker = WorkerAgent(agent_id="worker-1", name="Data Analyst")
worker.set_work_function(my_work_function)
```

### 4. Message System
Enables communication between agents.

```python
from src import Message, MessageType

message = Message(
    type=MessageType.TASK_ASSIGNMENT,
    sender_id="orchestrator",
    receiver_id="worker-1",
    content=task
)
```

### 5. Task Management
Track task lifecycle from creation to completion.

```python
from src import Task, TaskStatus

task = Task(description="Process customer data")
task.assign("worker-1")
task.start()
task.complete(result)
```

## Installation

Clone the repository:

```bash
git clone <repository-url>
cd claude-code-agents
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Web UI

The framework includes a beautiful web-based interface for easy agent management!

**Launch the Web UI:**

```bash
# On Windows:
start_ui.bat

# On Linux/Mac:
./start_ui.sh
```

Then open your browser to `http://localhost:5000`

**Features:**
- Create custom worker agents with different specializations
- Build orchestrators by selecting worker combinations
- Assign and monitor tasks in real-time
- View task results and execution history
- Reset and reconfigure the entire system

**Available Worker Types:**
- **Data Analysis**: Analyzes datasets and finds patterns
- **Report Generation**: Generates comprehensive reports
- **Data Validation**: Validates data integrity and quality
- **Machine Learning**: Trains and evaluates ML models
- **Custom Worker**: Generic worker for custom tasks

## Quick Start

### Basic Example

```python
from src import OrchestratorAgent, WorkerAgent, Task

# Create orchestrator
orchestrator = OrchestratorAgent()

# Create workers with work functions
def analyze_data(task):
    return {"analysis": "complete", "records": 1000}

worker = WorkerAgent(agent_id="worker-1")
worker.set_work_function(analyze_data)

# Connect worker to orchestrator
orchestrator.add_worker(worker)

# Create and assign task
task = Task(description="Analyze Q4 sales data")
orchestrator.assign_task(task)

# Process messages (in real app, this would be in a loop)
while worker.has_messages():
    message = worker.get_next_message()
    worker.process_message(message)

while orchestrator.has_messages():
    message = orchestrator.get_next_message()
    orchestrator.process_message(message)
```

### Running Examples

The framework includes comprehensive examples:

**Quick Start** - Use the startup scripts:
```bash
# On Windows:
start.bat

# On Linux/Mac:
./start.sh
```

**Basic Example** - Shows fundamental orchestration:
```bash
python examples/basic_example.py
```

**Advanced Example** - Demonstrates specialized workers and error handling:
```bash
python examples/advanced_example.py
```

## Key Capabilities

### 1. Task Assignment

The orchestrator automatically routes tasks to available workers:

```python
# Automatic assignment (round-robin)
orchestrator.assign_task(task)

# Assign to specific worker
orchestrator.assign_task(task, worker=worker2)
```

### 2. Clarification Requests

Workers can request guidance from the orchestrator:

```python
# In worker's work function
def complex_work(task):
    if uncertain_condition:
        # Request clarification
        self._request_clarification(
            task,
            "What format should the output be?"
        )
    return result
```

The orchestrator provides clarification:

```python
def custom_clarification(task, question):
    if "format" in question:
        return "Use JSON format"
    return "Proceed with best judgment"

orchestrator._provide_clarification = custom_clarification
```

### 3. Work Review

The orchestrator reviews all completed work:

```python
def validate_work(task):
    result = task.result
    # Check if result meets criteria
    if result.get("quality_score", 0) > 0.8:
        return True
    return False

orchestrator.validation_callback = validate_work
```

### 4. Status Tracking

Monitor task progress in real-time:

```python
# Check task status
status = orchestrator.get_task_status(task_id)

# Get all completed tasks
completed = orchestrator.get_completed_tasks()

# Get all tasks
all_tasks = orchestrator.get_all_tasks()
```

## Advanced Usage

### Custom Orchestrator

Extend the orchestrator for specialized behavior:

```python
class SmartOrchestrator(OrchestratorAgent):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.worker_specializations = {}

    def add_specialized_worker(self, worker, specialization):
        self.add_worker(worker)
        self.worker_specializations[worker.agent_id] = specialization

    def assign_task(self, task, worker=None):
        # Route based on required skill
        if task.metadata.get('required_skill'):
            skill = task.metadata['required_skill']
            worker = self._find_worker_by_skill(skill)

        super().assign_task(task, worker)
```

### Custom Worker

Create specialized workers:

```python
class DataAnalysisWorker(WorkerAgent):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.analysis_tools = []

    def add_tool(self, tool):
        self.analysis_tools.append(tool)

    def _execute_task(self, task):
        # Use specialized tools
        for tool in self.analysis_tools:
            result = tool.process(task)

        self._send_result(task, result)
```

### Error Handling

Implement retry logic:

```python
class ResilientOrchestrator(OrchestratorAgent):
    def _handle_error(self, message):
        super()._handle_error(message)

        task = self.tasks.get(message.task_id)
        retry_count = task.metadata.get('retries', 0)

        if retry_count < 3:
            task.metadata['retries'] = retry_count + 1
            task.status = TaskStatus.PENDING
            self.assign_task(task)
```

## Message Types

The framework supports these message types:

- `TASK_ASSIGNMENT`: Orchestrator assigns task to worker
- `TASK_RESULT`: Worker sends result to orchestrator
- `CLARIFICATION_REQUEST`: Worker asks for guidance
- `CLARIFICATION_RESPONSE`: Orchestrator provides guidance
- `STATUS_UPDATE`: Worker updates on progress
- `ERROR`: Worker reports an error

## Task States

Tasks progress through these states:

- `PENDING`: Task created, not yet assigned
- `ASSIGNED`: Task assigned to a worker
- `IN_PROGRESS`: Worker is executing the task
- `AWAITING_CLARIFICATION`: Worker needs guidance
- `COMPLETED`: Task finished
- `FAILED`: Task failed with error
- `REVIEWED`: Orchestrator approved the work

## Project Structure

```
claude-code-agents/
├── src/
│   ├── __init__.py          # Package exports
│   ├── agent.py             # Base agent class
│   ├── message.py           # Message system
│   ├── task.py              # Task management
│   ├── orchestrator.py      # Orchestrator agent
│   └── worker.py            # Worker agent
├── examples/
│   ├── basic_example.py     # Basic usage
│   └── advanced_example.py  # Advanced patterns
├── tests/
│   └── (test files)
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## Use Cases

This framework is ideal for:

- **Data Processing Pipelines**: Distribute data processing across specialized workers
- **ML Workflows**: Coordinate data prep, training, and evaluation agents
- **Report Generation**: Parallel report creation with review
- **Automated Testing**: Orchestrate test execution across multiple agents
- **Content Creation**: Manage content generation, review, and refinement
- **Research Tasks**: Coordinate research agents with quality control

## Best Practices

1. **Define Clear Work Functions**: Each worker should have a well-defined work function
2. **Use Metadata**: Store additional context in task metadata
3. **Implement Validation**: Add custom validation logic to the orchestrator
4. **Handle Errors Gracefully**: Implement retry logic and error recovery
5. **Log Everything**: Use the built-in logging for debugging
6. **Keep Workers Stateless**: Workers should not maintain state between tasks
7. **Use Clarification Wisely**: Request clarification only when truly needed

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## License

MIT License

## Future Enhancements

- [ ] Async/await support for concurrent execution
- [ ] Persistent message queue (Redis/RabbitMQ)
- [ ] Web dashboard for monitoring
- [ ] Dynamic worker scaling
- [ ] Agent performance metrics
- [ ] Task prioritization
- [ ] Checkpoint/resume capabilities
- [ ] Multi-level orchestration (orchestrators managing orchestrators)
