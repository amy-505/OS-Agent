# OS Agent - Usage Guide

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

```python
from langchain_community.llms import LlamaCpp
from src.agent import OSAgent
from src.config.settings import AGENT_CONFIG, MODEL_CONFIG

# Initialize LLM
llm = LlamaCpp(
    model_path=MODEL_CONFIG['model_path'],
    n_gpu_layers=AGENT_CONFIG['gpu_layers'],
    temperature=AGENT_CONFIG['temperature'],
    max_tokens=AGENT_CONFIG['max_tokens'],
    verbose=False,
)

# Create agent
agent = OSAgent(llm, bot_name=AGENT_CONFIG['bot_name'])

# Process commands
response = agent.process_command("list files in current directory")
print(response)
```

## Interactive Mode

```bash
cd /media/khashi/AE1ADE8D1ADE5247/programming/Agent
./venv/bin/python src/main.py
```

Type commands and the agent responds. Type 'exit' to quit.

## Memory Features

The agent remembers previous commands and uses that context:

```
You: list all python files
khast: find . -name "*.py"

You: count them
khast: find . -name "*.py" | wc -l
```

The agent understands "them" refers to the Python files from the previous command.

## Customization

### Change Agent Persona
Edit `src/config/settings.py`:
```python
AGENT_CONFIG['persona'] = "Your custom persona..."
```

### Adjust LLM Parameters
```python
AGENT_CONFIG['temperature'] = 0.5  # More creative (0-1)
AGENT_CONFIG['max_tokens'] = 150   # Shorter responses
```

### Add Allowed Commands
```python
ALLOWED_COMMANDS.add('your_command')
```

## Examples

See `examples/` directory for:
- `basic_usage.py` - Simple conversation
- `advanced_usage.py` - Complex scenarios
- `command_execution.py` - Direct command execution

## Troubleshooting

- Model loading issues: Check model path in settings
- GPU memory error: Reduce `gpu_layers`
- Slow responses: Lower `context_window` or `max_tokens`
- Unwanted extra text: Lower `temperature` to 0.1
