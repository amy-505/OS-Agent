"""
Input validation utilities
"""

import re
from typing import Tuple


class InputValidator:
    """Validate and sanitize user inputs"""

    # Dangerous patterns that shouldn't be in commands
    DANGEROUS_PATTERNS = [
        r";\s*rm\s+-rf",  # Chained dangerous commands
        r"\|\s*nc\s",  # Piping to netcat
        r">\s*/dev/mem",  # Writing to memory
        r"`.*`",  # Command substitution backticks
    ]

    @staticmethod
    def is_safe_input(user_input: str) -> Tuple[bool, str]:
        """
        Check if input is safe

        Args:
            user_input: User input to validate

        Returns:
            Tuple of (is_safe, reason)
        """
        if not user_input or len(user_input) == 0:
            return False, "Empty input"

        if len(user_input) > 1000:
            return False, "Input too long"

        for pattern in InputValidator.DANGEROUS_PATTERNS:
            if re.search(pattern, user_input):
                return False, f"Dangerous pattern detected: {pattern}"

        return True, "OK"

    @staticmethod
    def sanitize_input(user_input: str) -> str:
        """Remove potentially dangerous characters"""
        # Remove multiple consecutive spaces
        user_input = re.sub(r"\s+", " ", user_input)
        # Strip leading/trailing whitespace
        user_input = user_input.strip()
        return user_input
