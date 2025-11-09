"""
Enhanced database module for managing employees and attendance records.
"""
import sqlite3
import os
from datetime import datetime, date
from typing import List, Tuple, Optional

class Database:
    def __init__(self, db_path: str = "attendance.db"):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Create database tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if old 'users' table exists and migrate
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='users'
        """)
        if cursor.fetchone():
            # Migrate old users table to employees table
            try:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS employees (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        employee_id TEXT UNIQUE NOT NULL,
                        name TEXT NOT NULL,
                        email TEXT,
                        phone TEXT,
                        department TEXT,
                        position TEXT,
                        image_path TEXT NOT NULL,
                        encoding_path TEXT NOT NULL,
                        status TEXT DEFAULT 'Active',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Copy data from users to employees
                cursor.execute("""
                    INSERT OR IGNORE INTO employees (employee_id, name, email, phone, 
                                                    department, position, image_path, encoding_path)
                    SELECT user_id, name, email, '', '', '', image_path, encoding_path
                    FROM users
                """)
                
                # Update attendance table if it exists with old schema
                cursor.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name='attendance'
                """)
                if cursor.fetchone():
                    # Add department column if it doesn't exist
                    try:
                        cursor.execute("ALTER TABLE attendance ADD COLUMN department TEXT")
                    except:
                        pass  # Column might already exist
                    try:
                        cursor.execute("ALTER TABLE attendance ADD COLUMN status TEXT DEFAULT 'Present'")
                    except:
                        pass  # Column might already exist
                    
                    # Note: SQLite doesn't support RENAME COLUMN directly
                # If user_id exists, we'll handle it in queries
                # For now, we'll work with both column names for compatibility
                
                conn.commit()
            except Exception as e:
                print(f"Migration note: {e}")
        
        # Employees table (enhanced)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                department TEXT,
                position TEXT,
                image_path TEXT NOT NULL,
                encoding_path TEXT NOT NULL,
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Attendance table (enhanced)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                name TEXT NOT NULL,
                department TEXT,
                date DATE NOT NULL,
                time TIME NOT NULL,
                status TEXT DEFAULT 'Present',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for faster queries (after table is created)
        try:
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_attendance_date 
                ON attendance(date)
            ''')
            
            # Check which ID column exists before creating index
            cursor.execute("PRAGMA table_info(attendance)")
            columns = [col[1] for col in cursor.fetchall()]
            if columns:  # Table exists and has columns
                id_column = 'employee_id' if 'employee_id' in columns else 'user_id'
                cursor.execute(f'''
                    CREATE INDEX IF NOT EXISTS idx_attendance_employee 
                    ON attendance({id_column})
                ''')
        except Exception as e:
            # Table might not exist yet or index creation failed
            pass
        
        conn.commit()
        conn.close()
    
    def add_employee(self, employee_id: str, name: str, email: str, phone: str,
                    department: str, position: str, image_path: str, encoding_path: str) -> bool:
        """Add a new employee to the database."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO employees (employee_id, name, email, phone, department, 
                                     position, image_path, encoding_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (employee_id, name, email, phone, department, position, image_path, encoding_path))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False  # Employee ID already exists
        except Exception as e:
            print(f"Error adding employee: {e}")
            return False
    
    def get_employee(self, employee_id: str) -> Optional[Tuple]:
        """Get employee information by employee_id."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM employees WHERE employee_id = ?', (employee_id,))
        employee = cursor.fetchone()
        conn.close()
        return employee
    
    def get_all_employees(self) -> List[Tuple]:
        """Get all registered employees."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, employee_id, name, email, phone, department, position, status 
            FROM employees 
            ORDER BY name
        ''')
        employees = cursor.fetchall()
        conn.close()
        return employees
    
    def search_employees(self, query: str) -> List[Tuple]:
        """Search employees by name, employee_id, or department."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        search_term = f"%{query}%"
        cursor.execute('''
            SELECT id, employee_id, name, email, phone, department, position, status 
            FROM employees 
            WHERE name LIKE ? OR employee_id LIKE ? OR department LIKE ? OR email LIKE ?
            ORDER BY name
        ''', (search_term, search_term, search_term, search_term))
        employees = cursor.fetchall()
        conn.close()
        return employees
    
    def update_employee(self, employee_id: str, name: str, email: str, phone: str,
                       department: str, position: str, status: str) -> bool:
        """Update employee information."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE employees 
                SET name = ?, email = ?, phone = ?, department = ?, 
                    position = ?, status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE employee_id = ?
            ''', (name, email, phone, department, position, status, employee_id))
            conn.commit()
            success = cursor.rowcount > 0
            conn.close()
            return success
        except Exception as e:
            print(f"Error updating employee: {e}")
            return False
    
    def delete_employee(self, employee_id: str) -> bool:
        """Delete an employee."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM employees WHERE employee_id = ?', (employee_id,))
            conn.commit()
            success = cursor.rowcount > 0
            conn.close()
            return success
        except Exception as e:
            print(f"Error deleting employee: {e}")
            return False
    
    def mark_attendance(self, employee_id: str, name: str, department: str = "") -> bool:
        """Mark attendance for an employee."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check table schema
            cursor.execute("PRAGMA table_info(attendance)")
            columns = [col[1] for col in cursor.fetchall()]
            id_column = 'employee_id' if 'employee_id' in columns else 'user_id'
            has_department = 'department' in columns
            has_status = 'status' in columns
            
            # Get current date and time
            now = datetime.now()
            date_str = now.strftime('%Y-%m-%d')
            time_str = now.strftime('%H:%M:%S')
            
            # Check if attendance already marked today
            cursor.execute(f'''
                SELECT id FROM attendance 
                WHERE {id_column} = ? AND date = ?
            ''', (employee_id, date_str))
            
            if cursor.fetchone():
                conn.close()
                return False  # Attendance already marked today
            
            # Build insert query based on available columns
            if has_department and has_status:
                cursor.execute(f'''
                    INSERT INTO attendance ({id_column}, name, department, date, time, status)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (employee_id, name, department, date_str, time_str, 'Present'))
            elif has_department:
                cursor.execute(f'''
                    INSERT INTO attendance ({id_column}, name, department, date, time)
                    VALUES (?, ?, ?, ?, ?)
                ''', (employee_id, name, department, date_str, time_str))
            else:
                cursor.execute(f'''
                    INSERT INTO attendance ({id_column}, name, date, time)
                    VALUES (?, ?, ?, ?)
                ''', (employee_id, name, date_str, time_str))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error marking attendance: {e}")
            return False
    
    def get_attendance_records(self, date_filter: Optional[str] = None, 
                              employee_id: Optional[str] = None,
                              department: Optional[str] = None,
                              limit: Optional[int] = None) -> List[Tuple]:
        """Get attendance records with optional filters."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if table has user_id column (old schema) or employee_id (new schema)
        cursor.execute("PRAGMA table_info(attendance)")
        columns = [col[1] for col in cursor.fetchall()]
        id_column = 'employee_id' if 'employee_id' in columns else 'user_id'
        
        query = f'SELECT * FROM attendance WHERE 1=1'
        params = []
        
        if date_filter:
            query += ' AND date = ?'
            params.append(date_filter)
        if employee_id:
            query += f' AND {id_column} = ?'
            params.append(employee_id)
        if department and 'department' in columns:
            query += ' AND department = ?'
            params.append(department)
        
        query += ' ORDER BY timestamp DESC'
        
        if limit:
            query += ' LIMIT ?'
            params.append(limit)
        
        cursor.execute(query, params)
        records = cursor.fetchall()
        conn.close()
        return records
    
    def get_employee_attendance(self, employee_id: str, limit: int = 100) -> List[Tuple]:
        """Get attendance records for a specific employee."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check which ID column exists
        cursor.execute("PRAGMA table_info(attendance)")
        columns = [col[1] for col in cursor.fetchall()]
        id_column = 'employee_id' if 'employee_id' in columns else 'user_id'
        
        cursor.execute(f'''
            SELECT * FROM attendance 
            WHERE {id_column} = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (employee_id, limit))
        records = cursor.fetchall()
        conn.close()
        return records
    
    def get_today_attendance_count(self) -> int:
        """Get count of employees who marked attendance today."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check which ID column exists
        cursor.execute("PRAGMA table_info(attendance)")
        columns = [col[1] for col in cursor.fetchall()]
        if not columns:  # Table doesn't exist yet
            conn.close()
            return 0
        id_column = 'employee_id' if 'employee_id' in columns else 'user_id'
        
        today = date.today().strftime('%Y-%m-%d')
        cursor.execute(f'SELECT COUNT(DISTINCT {id_column}) FROM attendance WHERE date = ?', (today,))
        count = cursor.fetchone()[0] or 0
        conn.close()
        return count
    
    def get_total_employees(self) -> int:
        """Get total number of active employees."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM employees WHERE status = "Active"')
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_departments(self) -> List[str]:
        """Get list of all departments."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT DISTINCT department FROM employees WHERE department IS NOT NULL AND department != ""')
        departments = [row[0] for row in cursor.fetchall()]
        conn.close()
        return departments
    
    def get_attendance_stats(self, start_date: str, end_date: str) -> dict:
        """Get attendance statistics for a date range."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check table schema
        cursor.execute("PRAGMA table_info(attendance)")
        columns = [col[1] for col in cursor.fetchall()]
        id_column = 'employee_id' if 'employee_id' in columns else 'user_id'
        has_department = 'department' in columns
        
        # Total attendance records
        cursor.execute('''
            SELECT COUNT(*) FROM attendance 
            WHERE date BETWEEN ? AND ?
        ''', (start_date, end_date))
        total_records = cursor.fetchone()[0]
        
        # Unique employees
        cursor.execute(f'''
            SELECT COUNT(DISTINCT {id_column}) FROM attendance 
            WHERE date BETWEEN ? AND ?
        ''', (start_date, end_date))
        unique_employees = cursor.fetchone()[0]
        
        # Attendance by department (only if department column exists)
        by_department = {}
        if has_department:
            cursor.execute('''
                SELECT department, COUNT(*) as count 
                FROM attendance 
                WHERE date BETWEEN ? AND ? AND department IS NOT NULL AND department != ''
                GROUP BY department
                ORDER BY count DESC
            ''', (start_date, end_date))
            by_department = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            'total_records': total_records,
            'unique_employees': unique_employees,
            'by_department': by_department
        }
    
    # Backward compatibility methods
    def add_user(self, name: str, user_id: str, email: str, image_path: str, encoding_path: str) -> bool:
        """Backward compatibility: Add user (maps to add_employee)."""
        return self.add_employee(user_id, name, email, "", "", "", image_path, encoding_path)
    
    def get_user(self, user_id: str) -> Optional[Tuple]:
        """Backward compatibility: Get user (maps to get_employee)."""
        return self.get_employee(user_id)
