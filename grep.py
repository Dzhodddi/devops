import os
import re

def codebase_grep(search_directory: str, pattern: str, file_extension: str = None, case_sensitive: bool = False) -> list:
    """Search directory for regex pattern matches"""
    results = []
    flags = 0 if case_sensitive else re.IGNORECASE
    ignored_dirs = {'.git', 'node_modules', 'venv', '.venv', '__pycache__'}

    for root, dirs, files in os.walk(search_directory):
        # Remove ignored directories from walk
        dirs[:] = [d for d in dirs if d not in ignored_dirs]

        for file in files:
            if file_extension and not file.endswith(file_extension):
                continue

            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                    matches = re.findall(pattern, content, flags=flags)
                    if matches:
                        results.append({
                            'file': file_path,
                            'matches': matches
                        })
                        if len(results) >= 100:
                            return results
            except (UnicodeDecodeError, UnicodeError):
                # Skip binary files
                continue

    return results