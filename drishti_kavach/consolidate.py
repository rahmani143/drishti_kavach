import os
import fnmatch

def should_ignore(file_path, ignore_list):
    # Normalize path to forward slashes for matching
    normalized_path = file_path.replace(os.sep, '/').strip('/')
    path_parts = normalized_path.split('/')
    
    for pattern in ignore_list:
        clean_pattern = pattern.strip('/')
        
        # Exact folder match or parent folder match
        if pattern.endswith('/'):
            if normalized_path.startswith(clean_pattern) or clean_pattern in path_parts:
                return True
        # Wildcard file extension match
        elif pattern.startswith('*.'):
            if fnmatch.fnmatch(os.path.basename(normalized_path), pattern):
                return True
        # Exact file match
        elif normalized_path == clean_pattern or os.path.basename(normalized_path) == clean_pattern:
            return True
            
    return False

def consolidate_code(output_filename="consolidated_code.txt"):
    # Target rules based on your exact file tree output
    ignore_list = [
        # Folders to skip completely
        'drishti_kavach_env/',
        '__pycache__/',
        'face_recognition/dataset/',
        'ocr_detection/datasets/', # We handle the single file exception below
        'ocr_detection/number_plate_pic/number_plates_pics/',
        'ocr_detection/number_plate_pic/car images/',
        'ocr_detection/runs/',
        'video_input/',
        'weapon_detection/crime.v10i.yolov8/',
        
        # Extensions to ignore
        '*.zip',
        '*.npz',
        '*.pt',
        '*.onnx',
        '*.pkl',
        '*.mp4',
        '*.jpg',
        '*.pyc',
        '*.h5',
        
        # Individual files to ignore
        'processed_video.mp4',
        '15-43-30.mp4',
        output_filename
    ]
    
    # Specific file to keep even if its parent folder is ignored
    explicit_include = 'ocr_detection/datasets/dataset_splitter.py'

    with open(output_filename, 'w', encoding='utf-8') as outfile:
        for root, dirs, files in os.walk('.'):
            for file in files:
                full_path = os.path.join(root, file)
                # Get path relative to where the script runs
                relative_path = os.path.relpath(full_path, '.').replace(os.sep, '/')
                
                # Check for the explicit include first
                if relative_path == explicit_include:
                    pass
                # Check if the file path sits in an ignored directory or matches an extension
                elif should_ignore(relative_path, ignore_list):
                    continue
                
                # Read text and code files, skip binaries
                try:
                    with open(full_path, 'r', encoding='utf-8') as infile:
                        content = infile.read()
                        
                    # Write clean headers and plain code copy-paste
                    outfile.write("=" * 80 + "\n")
                    outfile.write(f"FILE: {relative_path}\n")
                    outfile.write("=" * 80 + "\n\n")
                    outfile.write(content)
                    outfile.write("\n\n")
                except (UnicodeDecodeError, PermissionError):
                    # Silently skip binary formats or notebook files if corrupted
                    continue

    print(f"Successfully created: {output_filename}")

if __name__ == "__main__":
    consolidate_code()