"""
Memory management for the OS Agent
"""

from datetime import datetime
from typing import List, Dict, Any


class ConversationMemory:
    """Extended memory with command history tracking"""

    def __init__(self, max_history: int = 50):
        self.max_history = max_history
        self.history = []
        self.command_count = 0

    def add_exchange(self, user_input: str, agent_response: str) -> None:
        """Add a user-agent exchange to memory"""
        exchange = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "agent_response": agent_response,
            "command_id": self.command_count,
        }

        self.history.append(exchange)
        self.command_count += 1

        # Keep only recent history
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history :]

    def get_recent_exchanges(self, count: int = 5) -> List[Dict[str, Any]]:
        """Get recent exchanges"""
        return self.history[-count:]

    def get_exchange_by_id(self, command_id: int) -> Dict[str, Any] or None:
        """Get specific exchange by command ID"""
        for exchange in self.history:
            if exchange["command_id"] == command_id:
                return exchange
        return None

    def get_formatted_history(self) -> str:
        """Get history formatted as string for LLM context"""
        formatted = []
        for exchange in self.history[-10:]:  # Last 10 exchanges
            formatted.append(f"Human: {exchange['user_input']}")
            formatted.append(f"Agent: {exchange['agent_response']}")
        return "\n".join(formatted)

    def clear(self) -> None:
        """Clear all history"""
        self.history = []
        self.command_count = 0

    def save_to_file(self, filepath: str) -> None:
        """Save history to file"""
        import json

        with open(filepath, "w") as f:
            json.dump(self.history, f, indent=2)

    def load_from_file(self, filepath: str) -> None:
        """Load history from file"""
        import json

        try:
            with open(filepath, "r") as f:
                self.history = json.load(f)
                self.command_count = len(self.history)
        except FileNotFoundError:
            pass
