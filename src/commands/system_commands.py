"""
System operation commands
"""


class SystemCommands:
    """Handle system-related operations"""

    @staticmethod
    def get_current_directory():
        """Get current working directory"""
        return "pwd"

    @staticmethod
    def get_system_info():
        """Get system information"""
        return "uname -a"

    @staticmethod
    def get_disk_usage():
        """Get disk usage"""
        return "df -h"

    @staticmethod
    def get_memory_usage():
        """Get memory usage"""
        return "free -h"

    @staticmethod
    def list_processes():
        """List running processes"""
        return "ps aux"

    @staticmethod
    def get_current_user():
        """Get current user"""
        return "whoami"

    @staticmethod
    def get_current_date():
        """Get current date and time"""
        return "date"

    @staticmethod
    def check_internet():
        """Check internet connectivity"""
        return "ping -c 1 8.8.8.8"
