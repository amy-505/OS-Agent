# Fallback Reasoning & Custom Command Execution

## Overview

The **think_and_execute** tool is a fallback mechanism that allows your OS Agent to reason about problems and execute custom shell commands when no predefined tools are available for a task.

## How It Works

### Decision Flow

```
User Request
    ↓
Is there a predefined tool? 
    ├─ YES → Use that tool (preferred)
    └─ NO → Can the task be done with shell commands?
             ├─ YES → Use think_and_execute
             └─ NO → Ask user to rephrase
```

### Why This Feature?

Without think_and_execute, the agent would only be able to perform tasks that exactly match its predefined tools. This limits flexibility. With it:

- ✅ Handle tasks that require custom command combinations
- ✅ Execute specialized tools not in the predefined set
- ✅ Adapt to user requests without constant tool additions
- ✅ Maintain safety through command validation

## Using the Tool

### In Agent Prompts

The agent automatically uses `think_and_execute` when:
1. A task doesn't match any predefined tool
2. The task CAN be accomplished with shell commands
3. All safety checks pass

### Manual Tool Definition

```python
@tool
def think_and_execute(reasoning: str, command: str) -> str:
    """
    Args:
        reasoning: Explain what you're trying to accomplish
        command: The shell command to execute
    
    Returns:
        Command output or error message
    """
```

## Examples

### Example 1: Compress Files
```
User: "Compress all .txt files in my home directory"
Agent Reasoning: "Need to use tar to compress files"
Command: tar -czf archive.tar.gz ~/text-files/*.txt
Result: [tar output]
```

### Example 2: Network Diagnostics
```
User: "Show all listening ports and their processes"
Agent Reasoning: "Need ss command for network info"
Command: ss -tulpn
Result: [network connections]
```

### Example 3: Log Analysis
```
User: "Find all errors in log files from the last hour"
Agent Reasoning: "Need to search logs with find and grep"
Command: find /var/log -newermt "1 hour ago" -exec grep -i "error" {} +
Result: [matching log lines]
```

## Safety Features

### Blocked Commands

The following patterns are automatically blocked for safety:
- `rm -rf` - Recursive deletion
- `dd` - Direct disk writing
- Fork bombs (`:(){:|:&};:`)
- `pkill`, `killall` - Process termination
- `mkfs`, `fdisk`, `parted` - Disk operations
- `shred`, `wipe`, `format` - Data destruction

### Allowed Commands

All executed commands must start with a command in `ALLOWED_COMMANDS` list:
- File operations: `ls`, `cp`, `mv`, `rm`, `mkdir`, `touch`, `cat`, `find`, `grep`
- System info: `uname`, `whoami`, `df`, `du`, `ps`, `top`
- Package management: `apt`, `pip`, `npm`, `yarn`
- Network: `ping`, `curl`, `wget`, `ifconfig`, `ip`, `netstat`, `ss`
- Text processing: `sed`, `awk`, `sort`, `uniq`, `wc`, `head`, `tail`
- And more...

### Timeout Protection

All commands have a timeout limit (default 5 seconds) to prevent hanging.

## Configuration

### In `src/config/settings.py`

```python
AGENT_CONFIG = {
    ...
    "command_timeout": 5,  # Timeout for all commands (seconds)
    ...
}

ALLOWED_COMMANDS = {
    "ls", "mkdir", "rm", "cp", "mv", ...
}
```

### Adding Commands

To allow additional commands:

```python
# src/config/settings.py
ALLOWED_COMMANDS = {
    ...
    "your_command",  # Add here
}
```

### Adding Dangerous Patterns

If you discover a dangerous pattern:

```python
# src/tools.py
DANGEROUS_PATTERNS = [
    "existing_pattern",
    "new_dangerous_pattern",  # Add here
]
```

## Best Practices

### 1. Prefer Predefined Tools
```python
# ❌ Bad: Using think_and_execute for something with a tool
think_and_execute("read config.txt", "cat config.txt")

# ✅ Good: Use the predefined read_file tool
read_file("config.txt")
```

### 2. Clear Reasoning
```python
# ❌ Bad: Vague reasoning
think_and_execute("need info", "whoami")

# ✅ Good: Clear, specific reasoning
think_and_execute("Need to identify current user for permission checks", "whoami")
```

### 3. Safe Commands
```python
# ❌ Bad: Dangerous pattern
think_and_execute("clean temp", "rm -rf /tmp/*")

# ✅ Good: Safer alternative
think_and_execute("safely remove temp files", "find /tmp -type f -maxdepth 1 -delete")
```

### 4. Test Commands First
```python
# For complex commands, test locally first
# Then add them when confident
think_and_execute("archive and backup config", "tar -czf config_backup.tar.gz /etc/config")
```

## Troubleshooting

### Command Not Allowed
```
Error: Command 'xyz' not in allowed commands list.
Solution: Add 'xyz' to ALLOWED_COMMANDS in settings.py
```

### Command Blocked for Safety
```
Error: Dangerous pattern detected in command
Solution: Rewrite command using safer alternatives
```

### Command Timeout
```
Error: Command timed out after 5 seconds
Solution: Optimize command or increase timeout in AGENT_CONFIG
```

## Advanced: Custom Tools vs Fallback

### When to Use Predefined Tools
- Frequently needed operations
- Complex logic/validation required
- Part of core agent functionality

### When to Use think_and_execute
- One-time operations
- Quick command combinations
- Tasks that don't need special handling

### When to Create New Tools
- Repeated across multiple agent instances
- Requires significant error handling
- Needs custom preprocessing

## Configuration Examples

### Restrict to Read-Only Commands
```python
# Only allow safe, read-only commands
ALLOWED_COMMANDS = {
    "ls", "cat", "grep", "find", "ps", "df", "du",
    "uname", "whoami", "date", "pwd"
}

DANGEROUS_PATTERNS = [
    "rm", "mv", "cp", "mkdir", "touch", "chmod", "chown"
]
```

### Add Development Tools
```python
ALLOWED_COMMANDS = {
    ...,
    "git", "docker", "python", "node", "npm", "yarn"
}
```

### Strict Security Mode
```python
# Maximum safety - minimize command options
ALLOWED_COMMANDS = {"ls", "cat", "find", "grep"}

DANGEROUS_PATTERNS = [
    "sudo", "sh", "bash", "eval", "|", "&", ";", ">>", ">"
]
```

## Testing Your Configuration

```python
# src/test_think_and_execute.py
from src.tools import think_and_execute

# Test allowed command
result = think_and_execute(
    "testing allowed command",
    "ls /home"
)
print(result)  # Should show directory listing

# Test blocked command
result = think_and_execute(
    "testing blocked pattern",
    "rm -rf /tmp/important"
)
print(result)  # Should show error: blocked for safety

# Test unauthorized command
result = think_and_execute(
    "testing unauthorized",
    "nano file.txt"
)
print(result)  # Should show: not in allowed list
```

## See Also

- [agent.py](../src/agent.py) - Agent implementation
- [tools.py](../src/tools.py) - Tool definitions
- [settings.py](../src/config/settings.py) - Configuration
- [examples/fallback_reasoning.py](fallback_reasoning.py) - Usage examples

