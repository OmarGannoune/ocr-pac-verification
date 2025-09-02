# file_utils.py
import os
import shutil

def ensure_directory(path):
    if not os.path.exists(path):
        os.makedirs(path)

def move_files(results, checklist):
    ensure_directory('to_review')
    ensure_directory('verified')
    
    for filename, counts in results.items():
        source = os.path.join('input', filename)
        
        # Check if any document count is below expected
        needs_review = any(counts[doc] < checklist[doc] for doc in checklist)
        
        if needs_review:
            dest = os.path.join('to_review', filename)
        else:
            dest = os.path.join('verified', filename)
            
        shutil.move(source, dest)