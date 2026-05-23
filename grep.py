import os
import re

class CodebaseGrepTool:
    @staticmethod
    def search_codebase(search_directory: str, pattern: str, file_extension: str = None, case_sensitive: bool = False) -> list:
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
                        for line_num, line in enumerate(f, 1):
                            if re.search(pattern, line, flags):
                                results.append({
                                    'file': file_path,
                                    'line': line_num,
                                    'content': line.rstrip('\n')
                                })
                                if len(results) >= 100:
                                    return results
                except UnicodeDecodeError:
                    # Skip binary files
                    continue
        return results