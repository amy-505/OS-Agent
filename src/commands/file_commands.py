"""
File operation commands
"""


class FileCommands:
    """Handle file-related operations"""

    @staticmethod
    def list_files(path="."):
        """List files in directory"""
        return f"ls {path}"

    @staticmethod
    def create_file(filepath):
        """Create a new file"""
        return f"touch {filepath}"

    @staticmethod
    def remove_file(filepath):
        """Remove a file"""
        return f"rm {filepath}"

    @staticmethod
    def copy_file(src, dst):
        """Copy file"""
        return f"cp {src} {dst}"

    @staticmethod
    def move_file(src, dst):
        """Move/rename file"""
        return f"mv {src} {dst}"

    @staticmethod
    def read_file(filepath):
        """Read file contents"""
        return f"cat {filepath}"

    @staticmethod
    def find_files(pattern, path="."):
        """Find files matching pattern"""
        return f"find {path} -name '{pattern}'"
