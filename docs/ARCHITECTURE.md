# OS Agent - Architecture & Project Structure

## Overview
The OS Agent is a modular operating system command assistant powered by LLM. It provides conversational command execution with memory management and safety features.

## Project Structure

```
Agent/
├── src/                          # Main source code
│   ├── __init__.py
│   ├── main.py                   # Entry point
│   ├── agent.py                  # Core agent class
│   ├── executor.py               # Command executor
│   ├── memory.py                 # Memory management
│   │
│   ├── commands/                 # Command modules
│   │   ├── __init__.py
│   │   ├── file_commands.py      # File operations
│   │   └── system_commands.py    # System operations
│   │
│   ├── utils/                    # Utility modules
│   │   ├── __init__.py
│   │   ├── logger.py             # Logging setup
│   │   └── validators.py         # Input validation
│   │
│   └── config/                   # Configuration
│       ├── __init__.py
│       └── settings.py           # Agent & model settings
│
├── core/                         # Legacy core modules
│   ├── __init__.py
│   ├── config.py
│   └── utils.py
│
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── test_agent.py
│   ├── test_executor.py
│   └── test_memory.py
│
├── docs/                         # Documentation
│   ├── ARCHITECTURE.md           # This file
│   ├── README.md                 # Usage guide
│   └── API.md                    # API reference
│
├── examples/                     # Usage examples
│   ├── basic_usage.py            # Basic conversation
│   ├── advanced_usage.py         # With custom commands
│   └── command_execution.py      # Direct command execution
│
├── logs/                         # Log files (created at runtime)
├── requirements.txt              # Python dependencies
├── setup.py                      # Package setup
└── .gitignore                    # Git ignore patterns
```

## Key Components

### 1. **Agent** (`src/agent.py`)
- Core agent class that orchestrates LLM interactions
- Manages conversation chain and memory
- Processes user input and returns cleaned responses
- Handles LLM initialization

### 2. **Executor** (`src/executor.py`)
- Executes system commands safely
- Validates commands against allowed list
- Captures output (stdout/stderr)
- Implements timeout protection

### 3. **Memory** (`src/memory.py`)
- Extended memory management beyond LangChain
- Tracks command history with timestamps
- Supports saving/loading history to files
- Provides formatted history for LLM context

### 4. **Commands** (`src/commands/`)
- Modular command definitions
- File operations: ls, cp, mv, rm, etc.
- System operations: disk usage, processes, etc.
- Easily extensible for new command types

### 5. **Utils** (`src/utils/`)
- **Logger**: Structured logging with file and console output
- **Validators**: Input sanitization and safety checks

### 6. **Config** (`src/config/`)
- Centralized configuration management
- Agent settings (persona, temperature, tokens)
- Model settings (path, type, parameters)
- Security configurations (allowed commands)

## Data Flow

```
User Input
    ↓
InputValidator (safety check)
    ↓
OSAgent.process_command()
    ↓
LLM (generate response)
    ↓
Response parsing & cleanup
    ↓
Memory storage
    ↓
Display output
```

## Configuration Options

Edit `src/config/settings.py` to customize:
- Agent persona and behavior
- LLM temperature and token limits
- Memory window size
- GPU layers and batch size
- Command timeout
- Allowed commands whitelist

## Extension Points

### Adding New Commands
Create a new class in `src/commands/`:
```python
class CustomCommands:
    @staticmethod
    def my_command(arg1, arg2):
        return f"command {arg1} {arg2}"
```

### Custom Validators
Extend `InputValidator` in `src/utils/validators.py` with additional safety checks.

### Custom Memory
Extend `ConversationMemory` in `src/memory.py` for specialized tracking.

## Security Features
- Command whitelist (allowed commands only)
- Input validation and sanitization
- Timeout protection on execution
- Dangerous pattern detection
- No shell metacharacter injection

## Performance Considerations
- Memory window limited to 10 exchanges (configurable)
- Command timeout set to 5 seconds
- GPU acceleration with configurable layers
- Batch processing optimization
