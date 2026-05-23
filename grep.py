import os
import re
from typing import Optional

def codebase_grep(
    search_directory: str,
    pattern: str,
    file_extension: Optional[str] = None,
    case_sensitive: bool = False
) -> list:
    """Search codebase for regex pattern with optional file extension filter"""
    results = []
    ignore_dirs = {'.git', 'node_modules', 'venv', '.venv', '__pycache__'}
    flags = 0 if case_sensitive else re.IGNORECASE

    for root, dirs, files in os.walk(search_directory):
        # Remove ignored directories from traversal
        dirs[:] = [d for d in dirs if os.path.join(root, d) not in ignore_dirs]
        
        for file in files:
            if file_extension and not file.endswith(file_extension):
                continue
            
            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    matches = re.finditer(pattern, content, flags)
                    
                for match in matches:
                    if len(results) >= 100:
                        break
                    results.append({
                        'file': file_path,
                        'match': match.group(),
                        'line': content.count('\n', 0, match.start()) + 1
                    })
            except (UnicodeDecodeError, PermissionError):
                # Skip binary files and access denied
                continue
    return results