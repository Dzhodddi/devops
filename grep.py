import os
import re

def codebase_grep(search_directory, pattern, file_extension=None, case_sensitive=False):
    results = []
    flags = 0 if case_sensitive else re.IGNORECASE
    ignored_dirs = {'.git', 'node_modules', 'venv', '.venv', '__pycache__'}

    for root, dirs, files in os.walk(search_directory):
        # Remove ignored directories from traversal
        dirs[:] = [d for d in dirs if os.path.join(root, d) not in ignored_dirs]

        for file in files:
            if file_extension and not file.endswith(file_extension):
                continue

            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    matches = re.finditer(pattern, content, flags=flags)
                    for match in matches:
                        results.append({
                            'file': file_path,
                            'line': content.split('\n')[match.start()].strip() if match.start() < len(content.split('\n')) else '',
                            'match': match.group()
                        })
                        if len(results) >= 100:
                            return results
            except (UnicodeDecodeError, OSError):
                # Skip binary files and handle file access errors
                continue

    return results