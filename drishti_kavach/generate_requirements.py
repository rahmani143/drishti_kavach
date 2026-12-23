import ast
import os
import sys

# Standard library modules to ignore (Python 3.10+)
STANDARD_LIBS = sys.stdlib_module_names if hasattr(sys, 'stdlib_module_names') else {
    'abc', 'argparse', 'ast', 'asyncio', 'base64', 'collections', 'contextlib',
    'copy', 'csv', 'datetime', 'enum', 'fnmatch', 'functools', 'glob', 'hashlib',
    'html', 'http', 'importlib', 'inspect', 'io', 'json', 'logging', 'math',
    'multiprocessing', 'os', 'pathlib', 'pickle', 'queue', 'random', 're',
    'shutil', 'signal', 'socket', 'sqlite3', 'ssl', 'string', 'subprocess',
    'sys', 'threading', 'time', 'tkinter', 'traceback', 'types', 'typing',
    'unittest', 'urllib', 'uuid', 'warnings', 'xml', 'zipfile', 'winsound'
}

# Mapping Python module import names to actual PyPI package names
MODULE_TO_PYPI = {
    'cv2': 'opencv-python',
    'PIL': 'Pillow',
    'sklearn': 'scikit-learn',
    'yaml': 'PyYAML',
}

def get_imports_from_file(file_path):
    """Extracts top-level import names from a python file."""
    imports = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            tree = ast.parse(f.read(), filename=file_path)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:  # Ignore relative imports
                    imports.add(node.module.split('.')[0])
    except (SyntaxError, UnicodeDecodeError):
        pass
    return imports

def generate_requirements(project_dir, output_file='requirements.txt'):
    """Scans the directory and writes unique external imports to a file with correct PyPI names."""
    detected_modules = set()
    local_modules = set()

    # Discover local directories & files so we don't include them as PyPI requirements
    for entry in os.listdir(project_dir):
        full_path = os.path.join(project_dir, entry)
        if os.path.isdir(full_path):
            local_modules.add(entry)

    # Walk through directory to find all Python files
    for root, dirs, files in os.walk(project_dir):
        dirs[:] = [d for d in dirs if d not in ('.venv', 'venv', 'env', '.git', '__pycache__', 'drishti_kavach_env')]
        
        for file in files:
            if file.endswith('.py'):
                module_name = file[:-3]
                local_modules.add(module_name)
                
                file_path = os.path.join(root, file)
                detected_modules.update(get_imports_from_file(file_path))

    # Exclude standard libraries and local modules/folders
    external_imports = detected_modules - STANDARD_LIBS - local_modules

    # Map import names to PyPI package names
    pypi_requirements = set()
    for mod in external_imports:
        if mod in MODULE_TO_PYPI:
            pypi_requirements.add(MODULE_TO_PYPI[mod])
        else:
            pypi_requirements.add(mod)

    # Write clean requirements.txt
    with open(output_file, 'w', encoding='utf-8') as f:
        for req in sorted(pypi_requirements):
            f.write(f"{req}\n")
            
    print(f"Created {output_file} with {len(pypi_requirements)} PyPI dependencies.")

if __name__ == "__main__":
    current_directory = os.getcwd()
    generate_requirements(current_directory)