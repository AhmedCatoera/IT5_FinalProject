import os
import shutil
from typing import Tuple

BASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'storage')
STUDENTS_DIR = os.path.join(BASE_DIR, 'students')


def ensure_directories():
    os.makedirs(STUDENTS_DIR, exist_ok=True)


def _student_dir(student_id: int) -> str:
    ensure_directories()
    d = os.path.join(STUDENTS_DIR, str(student_id))
    os.makedirs(d, exist_ok=True)
    return d


def save_student_photo(source_path: str, student_id: int) -> Tuple[bool, str, str]:
    try:
        dest_dir = _student_dir(student_id)
        _, ext = os.path.splitext(source_path)
        dest = os.path.join(dest_dir, f"photo{ext}")
        shutil.copy2(source_path, dest)
        return True, 'OK', dest
    except Exception as e:
        return False, str(e), ''


def save_student_document(source_path: str, student_id: int, doc_type: str) -> Tuple[bool, str, str]:
    try:
        dest_dir = _student_dir(student_id)
        basename = os.path.basename(source_path)
        # keep filename but prefix with doc type and timestamp
        safe_name = f"{int(__import__('time').time())}_{doc_type.replace(' ', '_')}_{basename}"
        dest = os.path.join(dest_dir, safe_name)
        shutil.copy2(source_path, dest)
        return True, 'OK', dest
    except Exception as e:
        return False, str(e), ''

