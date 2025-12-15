"""
Database module for SHS Student Registration System
Handles all database operations with proper error handling
"""

from typing import Optional, Dict, Tuple
from shs_registration.db import connection
import bcrypt
import os


def get_conn():
    """Get a database connection"""
    return connection.get_connection()


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    try:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    except Exception as e:
        raise RuntimeError(f"Password hashing failed: {e}")


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    try:
        if isinstance(hashed, str):
            hashed = hashed.encode()
        return bcrypt.checkpw(password.encode(), hashed)
    except Exception:
        return False


# ============================================================================
# AUTHENTICATION
# ============================================================================

def login(username: str, password: str) -> Optional[Dict]:
    """
    Authenticate user and return user info dict or None

    Returns dict with keys: id, username, role, student_id (if student)
    """
    # Special admin account
    if username == 'admin' and password == 'admin':
        return {'id': 0, 'username': 'admin', 'role': 'admin'}

    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        # Find account
        cur.execute("SELECT id, username, password_hash, role FROM accounts WHERE username = %s", (username,))
        account = cur.fetchone()

        if not account:
            cur.close()
            return None

        # Verify password
        if not verify_password(password, account['password_hash']):
            cur.close()
            return None

        # Build response
        result = {
            'id': account['id'],
            'username': account['username'],
            'role': account['role']
        }

        # For students, get student_id
        if account['role'] == 'student':
            cur.execute("SELECT id FROM students WHERE account_id = %s LIMIT 1", (account['id'],))
            student = cur.fetchone()
            if student:
                result['student_id'] = student['id']

        cur.close()
        return result

    except Exception as e:
        print(f"Login error: {e}")
        return None
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


# ============================================================================
# STUDENT REGISTRATION
# ============================================================================

def create_student_account(username: str, password: str, student_data: Dict) -> Tuple[bool, str, Optional[int]]:
    """
    Create student account with profile

    Returns: (success, message, student_id)
    """
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()

        # Validate inputs
        lrn = student_data.get('LRN', '').strip()
        if not lrn:
            return False, "LRN is required", None

        if not username or not password:
            return False, "Username and password required", None

        # Check duplicates
        cur.execute("SELECT id FROM accounts WHERE username = %s", (username,))
        if cur.fetchone():
            return False, "Username already exists", None

        cur.execute("SELECT id FROM students WHERE student_number = %s", (lrn,))
        if cur.fetchone():
            return False, "LRN already exists", None

        # Hash password
        pwd_hash = hash_password(password)

        # Create account
        cur.execute(
            "INSERT INTO accounts (username, password_hash, role) VALUES (%s, %s, %s)",
            (username, pwd_hash, 'student')
        )
        account_id = cur.lastrowid

        # Create parent if provided
        parent_id = None
        parent_name = f"{student_data.get('ParentFirstName', '')} {student_data.get('ParentLastName', '')}".strip()
        if parent_name and parent_name != ' ':
            cur.execute(
                "INSERT INTO parents (full_name, phone, email, address) VALUES (%s, %s, %s, %s)",
                (parent_name, student_data.get('ParentContact'), None, None)
            )
            parent_id = cur.lastrowid

        # Create student record
        cur.execute(
            """INSERT INTO students 
               (student_number, first_name, last_name, dob, grade_level, parent_id, account_id, track, strand, email, phone, address)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                lrn,
                student_data.get('FirstName', '').strip(),
                student_data.get('LastName', '').strip(),
                student_data.get('Birthdate'),
                student_data.get('GradeLevel'),
                parent_id,
                account_id,
                student_data.get('Track', ''),
                student_data.get('Strand', ''),
                student_data.get('Email', '').strip(),
                student_data.get('Contact', '').strip(),
                student_data.get('Address', '').strip()
            )
        )
        student_id = cur.lastrowid

        # Create registration record
        cur.execute(
            "INSERT INTO registration_records (student_id) VALUES (%s)",
            (student_id,)
        )

        conn.commit()
        cur.close()

        return True, f"Student created successfully (ID: {student_id})", student_id

    except Exception as e:
        print(f"Create student error: {e}")
        try:
            conn.rollback()
        except:
            pass
        return False, str(e), None
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


# ============================================================================
# STUDENT DATA RETRIEVAL
# ============================================================================

def get_student_by_id(student_id: int) -> Optional[Dict]:
    """Get student record by ID"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            """SELECT id, student_number, first_name, last_name, dob, grade_level, 
                      COALESCE(track, '') as track, COALESCE(strand, '') as strand,
                      COALESCE(email, '') as email, COALESCE(phone, '') as phone,
                      COALESCE(address, '') as address, account_id
               FROM students WHERE id = %s""",
            (student_id,)
        )
        student = cur.fetchone()
        cur.close()
        return student

    except Exception as e:
        print(f"Get student error: {e}")
        return None
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


def get_student_by_account(account_id: int) -> Optional[Dict]:
    """Get student record by account ID"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            """SELECT id, student_number, first_name, last_name, dob, grade_level,
                      COALESCE(track, '') as track, COALESCE(strand, '') as strand,
                      COALESCE(email, '') as email, COALESCE(phone, '') as phone,
                      COALESCE(address, '') as address, account_id
               FROM students WHERE account_id = %s LIMIT 1""",
            (account_id,)
        )
        student = cur.fetchone()
        cur.close()
        return student

    except Exception as e:
        print(f"Get student by account error: {e}")
        return None
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


# ============================================================================
# REGISTRATION MANAGEMENT
# ============================================================================

def get_all_registrations() -> list:
    """Get all registration records with student info for dashboard"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            """SELECT r.id as registration_id, r.student_id, r.status, 
                      r.submitted_at, r.processed_at, r.notes,
                      s.student_number, s.first_name, s.last_name,
                      COALESCE(s.track, '') as track, COALESCE(s.strand, '') as strand
               FROM registration_records r
               LEFT JOIN students s ON s.id = r.student_id
               ORDER BY r.submitted_at DESC"""
        )
        registrations = cur.fetchall()
        cur.close()
        return registrations if registrations else []

    except Exception as e:
        print(f"Get registrations error: {e}")
        return []
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


def get_registration_by_id(registration_id: int) -> Optional[Dict]:
    """Get a specific registration record"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            "SELECT id, student_id, status, submitted_at, processed_at, notes FROM registration_records WHERE id = %s",
            (registration_id,)
        )
        reg = cur.fetchone()
        cur.close()
        return reg

    except Exception as e:
        print(f"Get registration error: {e}")
        return None
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


def get_latest_registration(student_id: int) -> Optional[Dict]:
    """Get latest registration for a student"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            """SELECT id, status, submitted_at, processed_at, notes 
               FROM registration_records 
               WHERE student_id = %s 
               ORDER BY submitted_at DESC LIMIT 1""",
            (student_id,)
        )
        reg = cur.fetchone()
        cur.close()
        return reg

    except Exception as e:
        print(f"Get latest registration error: {e}")
        return None
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


def update_registration_status(registration_id: int, status: str, notes: str = None) -> Tuple[bool, str]:
    """Update registration status"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()

        if status not in ['pending', 'complete', 'rejected']:
            return False, "Invalid status"

        cur.execute(
            "UPDATE registration_records SET status = %s, notes = %s, processed_at = NOW() WHERE id = %s",
            (status, notes, registration_id)
        )
        conn.commit()
        cur.close()
        return True, "Status updated"

    except Exception as e:
        print(f"Update registration error: {e}")
        try:
            conn.rollback()
        except:
            pass
        return False, str(e)
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


def delete_registration(registration_id: int) -> Tuple[bool, str]:
    """Delete a registration"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()

        cur.execute("DELETE FROM registration_records WHERE id = %s", (registration_id,))
        conn.commit()
        cur.close()
        return True, "Registration deleted"

    except Exception as e:
        print(f"Delete registration error: {e}")
        try:
            conn.rollback()
        except:
            pass
        return False, str(e)
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


# ============================================================================
# DOCUMENTS
# ============================================================================

def get_documents(student_id: int) -> list:
    """Get all documents for a student"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            "SELECT id, doc_type, file_path, uploaded_at FROM documents WHERE student_id = %s ORDER BY uploaded_at DESC",
            (student_id,)
        )
        docs = cur.fetchall()
        cur.close()
        return docs if docs else []

    except Exception as e:
        print(f"Get documents error: {e}")
        return []
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


def save_document(student_id: int, doc_type: str, file_path: str) -> Tuple[bool, str]:
    """Save document record"""
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO documents (student_id, doc_type, file_path) VALUES (%s, %s, %s)",
            (student_id, doc_type, file_path)
        )
        conn.commit()
        cur.close()
        return True, "Document saved"

    except Exception as e:
        print(f"Save document error: {e}")
        try:
            conn.rollback()
        except:
            pass
        return False, str(e)
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass


def create_registrar_account(username: str, password: str, registrar_data: Dict) -> Tuple[bool, str]:
    """Create a registrar account and registrar profile.

    Returns (success, message). The registrar row will store full_name and email; office is optional.
    """
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()

        # basic validation
        if not username or not password:
            return False, 'Username and password are required'

        # duplicate username check
        cur.execute("SELECT id FROM accounts WHERE username = %s", (username,))
        if cur.fetchone():
            return False, 'Username already exists'

        # hash password and create account with role 'registrar'
        pwd_hash = hash_password(password)
        cur.execute("INSERT INTO accounts (username, password_hash, role) VALUES (%s, %s, %s)", (username, pwd_hash, 'registrar'))
        account_id = cur.lastrowid

        # create registrar profile
        full_name = f"{registrar_data.get('FirstName','').strip()} {registrar_data.get('LastName','').strip()}".strip()
        email = registrar_data.get('Email') or None
        office = registrar_data.get('Office') if registrar_data.get('Office') else None

        cur.execute("INSERT INTO registrars (account_id, full_name, email, office) VALUES (%s, %s, %s, %s)",
                    (account_id, full_name or None, email, office))
        registrar_id = cur.lastrowid

        # commit
        if hasattr(conn, 'commit'):
            conn.commit()
        cur.close()
        return True, 'OK'
    except Exception as e:
        try:
            cur.close()
        except Exception:
            pass
        try:
            if conn:
                conn.rollback()
        except Exception:
            pass
        return False, str(e)
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def get_pending_registrars():
    """Return registrars that appear pending approval.

    Uses `registrars` joined to `accounts`. If a registrar's linked account
    doesn't have role='registrar' we treat it as pending.
    Returns list of dicts with RegistrarID, AccountID, FirstName, LastName, Email, Username
    """
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        # Try to use an `approved` flag if present; else fallback to account role check
        try:
            cur.execute("SELECT r.id, r.account_id, r.full_name, r.email, a.username FROM registrars r LEFT JOIN accounts a ON a.id = r.account_id WHERE COALESCE(r.approved,0) = 0")
        except Exception:
            cur.execute("SELECT r.id, r.account_id, r.full_name, r.email, a.username, a.role FROM registrars r LEFT JOIN accounts a ON a.id = r.account_id WHERE a.role != 'registrar' OR a.role IS NULL")
        rows = cur.fetchall()
        cur.close()
        results = []
        for row in rows:
            # support both 5- and 6-column fetches
            rid = row[0]
            account_id = row[1] if len(row) > 1 else None
            full_name = row[2] if len(row) > 2 else ''
            email = row[3] if len(row) > 3 else ''
            username = row[4] if len(row) > 4 else ''
            first = ''
            last = ''
            if full_name:
                parts = full_name.split()
                first = parts[0]
                last = ' '.join(parts[1:]) if len(parts) > 1 else ''
            results.append({'RegistrarID': rid, 'AccountID': account_id, 'FirstName': first, 'LastName': last, 'Email': email, 'Username': username})
        return results
    except Exception as e:
        try:
            cur.close()
        except Exception:
            pass
        return []
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def approve_registrar(registrar_id: int) -> Tuple[bool, str]:
    """Mark a registrar as approved by setting their account role to 'registrar'.

    Returns (success, message).
    """
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT account_id FROM registrars WHERE id = %s", (registrar_id,))
        row = cur.fetchone()
        if not row:
            cur.close()
            return False, 'Registrar not found'
        account_id = row[0]
        try:
            cur.execute("UPDATE accounts SET role = %s WHERE id = %s", ('registrar', account_id))
        except Exception:
            pass
        # Optionally set approved flag if exists
        try:
            cur.execute("UPDATE registrars SET approved = 1 WHERE id = %s", (registrar_id,))
        except Exception:
            pass
        conn.commit()
        cur.close()
        return True, 'Registrar account approved.'
    except Exception as e:
        try:
            cur.close()
        except Exception:
            pass
        try:
            if conn:
                conn.rollback()
        except Exception:
            pass
        return False, str(e)
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def reject_registrar(registrar_id: int) -> Tuple[bool, str]:
    """Reject (delete) a registrar account and profile.

    Returns (success, message).
    """
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT account_id FROM registrars WHERE id = %s", (registrar_id,))
        row = cur.fetchone()
        if not row:
            cur.close()
            return False, 'Registrar not found'
        account_id = row[0]
        # delete registrars row and account
        cur.execute("DELETE FROM registrars WHERE id = %s", (registrar_id,))
        if account_id:
            cur.execute("DELETE FROM accounts WHERE id = %s", (account_id,))
        conn.commit()
        cur.close()
        return True, 'Registrar account rejected and removed.'
    except Exception as e:
        try:
            cur.close()
        except Exception:
            pass
        try:
            if conn:
                conn.rollback()
        except Exception:
            pass
        return False, str(e)
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


# ----------------------
# Admin / reporting helpers
# ----------------------

def get_total_student_registration_report():
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM registration_records")
        row = cur.fetchone()
        total_reg = int(row[0]) if row and row[0] is not None else 0
        # unique students
        cur.execute("SELECT COUNT(DISTINCT student_id) FROM registration_records")
        row = cur.fetchone()
        unique_students = int(row[0]) if row and row[0] is not None else 0
        # status counts
        cur.execute("SELECT COUNT(*) FROM registration_records WHERE status = 'pending'")
        row = cur.fetchone()
        pending = int(row[0]) if row and row[0] is not None else 0
        cur.execute("SELECT COUNT(*) FROM registration_records WHERE status = 'complete' OR status = 'approved'")
        row = cur.fetchone()
        approved = int(row[0]) if row and row[0] is not None else 0
        cur.execute("SELECT COUNT(*) FROM registration_records WHERE status = 'rejected'")
        row = cur.fetchone()
        rejected = int(row[0]) if row and row[0] is not None else 0
        cur.close()
        return {'total_registrations': total_reg, 'unique_students': unique_students, 'pending_count': pending, 'approved_count': approved, 'rejected_count': rejected}
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        return {'total_registrations': 0, 'unique_students': 0, 'pending_count': 0, 'approved_count': 0, 'rejected_count': 0}
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def get_registration_status_report():
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT status as RegistrationStatus, COUNT(*) as count, MIN(submitted_at) as earliest_date, MAX(submitted_at) as latest_date FROM registration_records GROUP BY status")
        rows = cur.fetchall()
        cur.close()
        results = []
        for r in rows:
            results.append({'RegistrationStatus': r[0], 'count': r[1], 'earliest_date': r[2], 'latest_date': r[3]})
        return results
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        return []
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def get_students_per_grade_level():
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT grade_level, COUNT(*) as student_count, (SELECT COUNT(*) FROM registration_records r JOIN students s2 ON s2.id = r.student_id WHERE s2.grade_level = s.grade_level) as registration_count FROM students s GROUP BY grade_level")
        rows = cur.fetchall()
        cur.close()
        results = [{'grade_level': r[0], 'student_count': r[1], 'registration_count': r[2]} for r in rows]
        return results
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        return []
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def get_students_per_track_strand():
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT COALESCE(track, '') as track, COALESCE(strand,'') as strand, COUNT(*) as student_count, (SELECT COUNT(*) FROM registration_records r JOIN students s2 ON s2.id = r.student_id WHERE COALESCE(s2.track,'')=COALESCE(s.track,'') AND COALESCE(s2.strand,'')=COALESCE(s.strand,'')) as registration_count FROM students s GROUP BY track, strand")
        rows = cur.fetchall()
        cur.close()
        results = [{'track': r[0], 'strand': r[1], 'student_count': r[2], 'registration_count': r[3]} for r in rows]
        return results
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        return []
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def get_document_submission_report():
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM documents")
        row = cur.fetchone()
        total_docs = int(row[0]) if row and row[0] is not None else 0
        cur.execute("SELECT COUNT(DISTINCT student_id) FROM documents")
        row = cur.fetchone()
        students_with_docs = int(row[0]) if row and row[0] is not None else 0
        cur.execute("SELECT COUNT(*) FROM registration_records")
        row = cur.fetchone()
        total_regs = int(row[0]) if row and row[0] is not None else 0
        # documents by type
        cur.execute("SELECT doc_type as DocumentType, COUNT(*) as count FROM documents GROUP BY doc_type")
        rows = cur.fetchall()
        docs_by_type = [{'DocumentType': r[0], 'count': r[1]} for r in rows]
        cur.close()
        return {'total_documents': total_docs, 'complete_registrations': students_with_docs, 'incomplete_registrations': max(0, total_regs - students_with_docs), 'total_registrations': total_regs, 'documents_by_type': docs_by_type}
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        return {'total_documents': 0, 'complete_registrations': 0, 'incomplete_registrations': 0, 'total_registrations': 0, 'documents_by_type': []}
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def get_registrar_activity_report():
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        # count processed registrations per registrar
        cur.execute("SELECT r.id, reg.full_name, reg.email, COUNT(rr.id) as reviews_count, SUM(CASE WHEN rr.status='complete' THEN 1 ELSE 0 END) as approved_count, SUM(CASE WHEN rr.status='rejected' THEN 1 ELSE 0 END) as rejected_count, MIN(rr.processed_at) as first_review, MAX(rr.processed_at) as last_review FROM registrars reg LEFT JOIN registration_records rr ON rr.registrar_id = reg.id GROUP BY reg.id, reg.full_name, reg.email")
        rows = cur.fetchall()
        cur.close()
        results = []
        for r in rows:
            rid = r[0]
            name = r[1] or ''
            email = r[2] or ''
            reviews = r[3] or 0
            approved = r[4] or 0
            rejected = r[5] or 0
            first = r[6]
            last = r[7]
            # split name
            parts = name.split()
            firstn = parts[0] if parts else ''
            lastn = ' '.join(parts[1:]) if len(parts) > 1 else ''
            results.append({'FirstName': firstn, 'LastName': lastn, 'Email': email, 'reviews_count': reviews, 'approved_count': approved, 'rejected_count': rejected, 'first_review': first, 'last_review': last})
        return results
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        return []
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass
