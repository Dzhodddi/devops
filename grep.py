import os
import re

EXCLUDE_DIRS = {'.git', 'node_modules', 'venv', '.venv', '__pycache__'}


def codebase_grep(
    search_directory: str,
    pattern: str,
    file_extension: str | None = None,
    case_sensitive: bool = False,
    max_results: int = 100,
) -> dict:
    """Search the text files under a directory for a regular expression.

    Case is ignored unless case_sensitive is set. file_extension works with or
    without the leading dot. Binary and unreadable files are skipped.

    Returns {'matches': [{'file', 'line', 'content'}], 'truncated': bool}.
    truncated is True if there are more matches than max_results.
    """
    matches = []
    compiled_pattern = re.compile(pattern, 0 if case_sensitive else re.IGNORECASE)
    suffix = '.' + file_extension.lstrip('.') if file_extension else ''

    for root, dirs, files in os.walk(search_directory):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDE_DIRS)

        for file in sorted(files):
            file_path = os.path.join(root, file)
            # Opening a pipe or device could block forever.
            if not file.endswith(suffix) or not os.path.isfile(file_path):
                continue

            try:
                with open(file_path, 'rb') as f:
                    if b'\0' in f.read(8192):
                        continue
                with open(file_path, encoding='utf-8', errors='replace') as f:
                    for line_num, line in enumerate(f, 1):
                        if not compiled_pattern.search(line):
                            continue
                        if len(matches) >= max_results:
                            return {'matches': matches, 'truncated': True}
                        matches.append({
                            'file': file_path,
                            'line': line_num,
                            'content': line.strip(),
                        })
            except OSError:
                continue
    return {'matches': matches, 'truncated': False}
