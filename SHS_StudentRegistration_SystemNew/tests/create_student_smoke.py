import os
import sys

# ensure package import
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from shs_registration.models.database import create_student_account, get_connection

student_data = {
    'LRN': 'TESTLRN12345',
    'FirstName': 'Test',
    'LastName': 'Student',
    'Birthdate': '2008-01-01',
    'GradeLevel': 'Grade 11',
    'Track': 'Academic Track',
    'Strand': 'STEM',
    'Email': 'teststudent@example.com',
    'Contact': '09171234567',
    'Address': '123 Test St',
    'ParentFirstName': 'Parent',
    'ParentLastName': 'Guardian',
    'ParentContact': '09179876543'
}

username = 'test_student_' + os.urandom(4).hex()
password = 'securepass'

ok, msg = create_student_account(username, password, student_data)
print('create_student_account ->', ok, msg)

# verify in DB
if ok:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute('SELECT id, student_number, first_name, last_name FROM students WHERE student_number = %s', (student_data['LRN'],))
        row = cur.fetchone()
        print('student row:', row)
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass

