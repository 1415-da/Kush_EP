"""
Enhanced Professional Employee Attendance System with Modern UI
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import cv2
from PIL import Image, ImageTk, ImageDraw, ImageFont
import os
from datetime import datetime, date, timedelta
import csv
from database import Database
from face_recognition_system import FaceRecognitionSystem
from camera_capture import CameraCapture

# Professional color scheme
COLORS = {
    'primary': '#2C3E50',
    'secondary': '#3498DB',
    'success': '#27AE60',
    'danger': '#E74C3C',
    'warning': '#F39C12',
    'info': '#17A2B8',
    'light': '#ECF0F1',
    'dark': '#34495E',
    'bg': '#FFFFFF',
    'card_bg': '#F8F9FA'
}

class ModernButton(ttk.Button):
    """Custom styled button"""
    def __init__(self, parent, **kwargs):
        style = ttk.Style()
        style.configure('Modern.TButton', 
                       font=('Helvetica', 10, 'bold'),
                       padding=10)
        kwargs['style'] = 'Modern.TButton'
        super().__init__(parent, **kwargs)

class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Attendance System - Face Recognition")
        self.root.geometry("1400x900")
        self.root.configure(bg=COLORS['bg'])
        
        # Initialize components
        self.db = Database()
        self.face_system = FaceRecognitionSystem()
        self.camera = CameraCapture()
        
        # Create directories
        os.makedirs("user_images", exist_ok=True)
        os.makedirs("encodings", exist_ok=True)
        os.makedirs("exports", exist_ok=True)
        
        # Variables
        self.current_frame = None
        self.capture_mode = False
        self.preview_running = False
        self.recognition_active = False
        self.last_recognized = None
        
        # Configure styles
        self.setup_styles()
        
        # Create GUI
        self.create_gui()
        
        # Start camera preview
        self.start_preview()
        
        # Load dashboard data (handle errors gracefully)
        try:
            self.update_dashboard()
        except Exception as e:
            print(f"Note: Could not update dashboard on startup: {e}")
    
    def setup_styles(self):
        """Setup modern styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles
        style.configure('Title.TLabel', font=('Helvetica', 24, 'bold'), 
                       foreground=COLORS['primary'], background=COLORS['bg'])
        style.configure('Heading.TLabel', font=('Helvetica', 14, 'bold'),
                       foreground=COLORS['dark'], background=COLORS['bg'])
        style.configure('Card.TFrame', background=COLORS['card_bg'], relief=tk.RAISED, borderwidth=1)
        style.configure('Stats.TLabel', font=('Helvetica', 18, 'bold'),
                       foreground=COLORS['secondary'], background=COLORS['card_bg'])
        style.configure('StatsLabel.TLabel', font=('Helvetica', 10),
                       foreground=COLORS['dark'], background=COLORS['card_bg'])
    
    def create_gui(self):
        """Create the main GUI with modern design"""
        # Header
        header = tk.Frame(self.root, bg=COLORS['primary'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        title_label = tk.Label(header, text="Employee Attendance System", 
                              font=('Helvetica', 28, 'bold'),
                              bg=COLORS['primary'], fg='white')
        title_label.pack(side=tk.LEFT, padx=20, pady=20)
        
        date_label = tk.Label(header, text="", 
                             font=('Helvetica', 12),
                             bg=COLORS['primary'], fg='white')
        date_label.pack(side=tk.RIGHT, padx=20, pady=20)
        self.update_date_label(date_label)
        
        # Main container with notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Dashboard Tab
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="📊 Dashboard")
        self.create_dashboard()
        
        # Mark Attendance Tab
        self.attendance_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.attendance_frame, text="✅ Mark Attendance")
        self.create_attendance_tab()
        
        # Employee Management Tab
        self.employee_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.employee_frame, text="👥 Employees")
        self.create_employee_tab()
        
        # Attendance Records Tab
        self.records_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.records_frame, text="📋 Records")
        self.create_records_tab()
        
        # Reports Tab
        self.reports_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.reports_frame, text="📈 Reports")
        self.create_reports_tab()
    
    def update_date_label(self, label):
        """Update date label"""
        current_date = datetime.now().strftime("%A, %B %d, %Y | %I:%M %p")
        label.config(text=current_date)
        label.after(1000, lambda: self.update_date_label(label))
    
    def create_dashboard(self):
        """Create dashboard with statistics"""
        # Stats cards container
        stats_container = ttk.Frame(self.dashboard_frame)
        stats_container.pack(fill=tk.X, padx=20, pady=20)
        
        # Total Employees Card
        self.total_emp_card = self.create_stat_card(stats_container, "Total Employees", "0", COLORS['secondary'])
        self.total_emp_card.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)
        
        # Today's Attendance Card
        self.today_att_card = self.create_stat_card(stats_container, "Today's Attendance", "0", COLORS['success'])
        self.today_att_card.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)
        
        # Departments Card
        self.dept_card = self.create_stat_card(stats_container, "Departments", "0", COLORS['warning'])
        self.dept_card.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)
        
        # This Week Attendance Card
        self.week_att_card = self.create_stat_card(stats_container, "This Week", "0", COLORS['info'])
        self.week_att_card.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)
        
        # Recent Activity
        activity_frame = ttk.LabelFrame(self.dashboard_frame, text="Recent Activity", padding=20)
        activity_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Activity list
        self.activity_tree = ttk.Treeview(activity_frame, 
                                         columns=("Employee", "Department", "Time", "Status"),
                                         show="headings", height=10)
        self.activity_tree.heading("Employee", text="Employee")
        self.activity_tree.heading("Department", text="Department")
        self.activity_tree.heading("Time", text="Time")
        self.activity_tree.heading("Status", text="Status")
        
        self.activity_tree.column("Employee", width=200)
        self.activity_tree.column("Department", width=150)
        self.activity_tree.column("Time", width=150)
        self.activity_tree.column("Status", width=100)
        
        scrollbar = ttk.Scrollbar(activity_frame, orient=tk.VERTICAL, command=self.activity_tree.yview)
        self.activity_tree.configure(yscrollcommand=scrollbar.set)
        
        self.activity_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Refresh button
        refresh_btn = ModernButton(activity_frame, text="🔄 Refresh", command=self.update_dashboard)
        refresh_btn.pack(pady=10)
    
    def create_stat_card(self, parent, title, value, color):
        """Create a statistic card"""
        card = ttk.Frame(parent, style='Card.TFrame', padding=20)
        
        title_label = ttk.Label(card, text=title, style='StatsLabel.TLabel')
        title_label.pack()
        
        value_label = ttk.Label(card, text=value, style='Stats.TLabel')
        value_label.pack(pady=5)
        value_label.color = color
        
        return card
    
    def create_attendance_tab(self):
        """Create attendance marking tab"""
        # Left side - Camera preview
        left_frame = ttk.Frame(self.attendance_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        camera_label_frame = ttk.LabelFrame(left_frame, text="Camera Preview", padding=10)
        camera_label_frame.pack(fill=tk.BOTH, expand=True)
        
        self.camera_preview_label = ttk.Label(camera_label_frame, text="Starting camera...",
                                             background='black', foreground='white')
        self.camera_preview_label.pack(expand=True, fill=tk.BOTH)
        
        # Recognition status
        self.recognition_status = ttk.Label(camera_label_frame, text="Ready",
                                           font=('Helvetica', 12, 'bold'),
                                           foreground=COLORS['info'])
        self.recognition_status.pack(pady=5)
        
        # Right side - Controls and info
        right_frame = ttk.Frame(self.attendance_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10, ipadx=20)
        
        # Instructions
        instructions = ttk.LabelFrame(right_frame, text="Instructions", padding=15)
        instructions.pack(fill=tk.X, pady=10)
        
        instruction_text = """
1. Position your face in the camera frame
2. Wait for face detection (green box)
3. System will automatically recognize you
4. Click 'Mark Attendance' to confirm
        """
        ttk.Label(instructions, text=instruction_text, justify=tk.LEFT).pack()
        
        # Mark Attendance button
        mark_btn = ModernButton(right_frame, text="✅ Mark Attendance", 
                               command=self.mark_attendance_enhanced,
                               style='Modern.TButton')
        mark_btn.pack(pady=20, fill=tk.X)
        
        # Employee info display
        self.employee_info_frame = ttk.LabelFrame(right_frame, text="Employee Information", padding=15)
        self.employee_info_frame.pack(fill=tk.X, pady=10)
        
        self.employee_info_label = ttk.Label(self.employee_info_frame, 
                                            text="No employee detected",
                                            font=('Helvetica', 11),
                                            justify=tk.LEFT)
        self.employee_info_label.pack()
        
        # Enable auto-recognition
        self.recognition_active = True
        self.auto_recognition_var = tk.BooleanVar(value=True)
        auto_recognition_cb = ttk.Checkbutton(right_frame, 
                                             text="Enable Auto-Recognition",
                                             variable=self.auto_recognition_var)
        auto_recognition_cb.pack(pady=10)
    
    def create_employee_tab(self):
        """Create employee management tab"""
        # Top bar with buttons
        top_bar = ttk.Frame(self.employee_frame)
        top_bar.pack(fill=tk.X, padx=10, pady=10)
        
        ModernButton(top_bar, text="➕ Add Employee", 
                    command=self.register_employee_enhanced).pack(side=tk.LEFT, padx=5)
        ModernButton(top_bar, text="✏️ Edit Employee", 
                    command=self.edit_employee).pack(side=tk.LEFT, padx=5)
        ModernButton(top_bar, text="🗑️ Delete Employee", 
                    command=self.delete_employee).pack(side=tk.LEFT, padx=5)
        ModernButton(top_bar, text="🔄 Refresh", 
                    command=self.load_employees).pack(side=tk.LEFT, padx=5)
        
        # Search bar
        search_frame = ttk.Frame(self.employee_frame)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', self.search_employees)
        
        # Employee table
        table_frame = ttk.Frame(self.employee_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.employee_tree = ttk.Treeview(table_frame,
                                         columns=("ID", "Name", "Email", "Department", "Position", "Status"),
                                         show="headings")
        
        self.employee_tree.heading("ID", text="Employee ID")
        self.employee_tree.heading("Name", text="Name")
        self.employee_tree.heading("Email", text="Email")
        self.employee_tree.heading("Department", text="Department")
        self.employee_tree.heading("Position", text="Position")
        self.employee_tree.heading("Status", text="Status")
        
        self.employee_tree.column("ID", width=120)
        self.employee_tree.column("Name", width=200)
        self.employee_tree.column("Email", width=200)
        self.employee_tree.column("Department", width=150)
        self.employee_tree.column("Position", width=150)
        self.employee_tree.column("Status", width=100)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.employee_tree.yview)
        self.employee_tree.configure(yscrollcommand=scrollbar.set)
        
        self.employee_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load employees (handle errors gracefully)
        try:
            self.load_employees()
        except Exception as e:
            print(f"Note: Could not load employees on startup: {e}")
    
    def create_records_tab(self):
        """Create attendance records tab"""
        # Filters
        filter_frame = ttk.LabelFrame(self.records_frame, text="Filters", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(filter_frame, text="Date:").grid(row=0, column=0, padx=5)
        self.record_date_entry = ttk.Entry(filter_frame, width=15)
        self.record_date_entry.insert(0, date.today().strftime('%Y-%m-%d'))
        self.record_date_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(filter_frame, text="Department:").grid(row=0, column=2, padx=5)
        self.record_dept_combo = ttk.Combobox(filter_frame, width=15)
        try:
            departments = self.db.get_departments()
            self.record_dept_combo['values'] = ['All'] + departments
        except Exception as e:
            self.record_dept_combo['values'] = ['All']
            print(f"Note: Could not load departments: {e}")
        self.record_dept_combo.set('All')
        self.record_dept_combo.grid(row=0, column=3, padx=5)
        
        ModernButton(filter_frame, text="🔍 Filter", 
                    command=self.filter_records).grid(row=0, column=4, padx=5)
        ModernButton(filter_frame, text="📥 Export CSV", 
                    command=self.export_attendance_csv).grid(row=0, column=5, padx=5)
        
        # Records table
        table_frame = ttk.Frame(self.records_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.records_tree = ttk.Treeview(table_frame,
                                        columns=("ID", "Name", "Department", "Date", "Time", "Status"),
                                        show="headings")
        
        self.records_tree.heading("ID", text="Employee ID")
        self.records_tree.heading("Name", text="Name")
        self.records_tree.heading("Department", text="Department")
        self.records_tree.heading("Date", text="Date")
        self.records_tree.heading("Time", text="Time")
        self.records_tree.heading("Status", text="Status")
        
        for col in ["ID", "Name", "Department", "Date", "Time", "Status"]:
            self.records_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.records_tree.yview)
        self.records_tree.configure(yscrollcommand=scrollbar.set)
        
        self.records_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load records (handle errors gracefully)
        try:
            self.load_records()
        except Exception as e:
            print(f"Note: Could not load records on startup: {e}")
    
    def create_reports_tab(self):
        """Create reports tab"""
        # Date range selection
        date_frame = ttk.LabelFrame(self.reports_frame, text="Date Range", padding=10)
        date_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(date_frame, text="From:").grid(row=0, column=0, padx=5)
        self.report_start_date = ttk.Entry(date_frame, width=15)
        self.report_start_date.insert(0, (date.today() - timedelta(days=7)).strftime('%Y-%m-%d'))
        self.report_start_date.grid(row=0, column=1, padx=5)
        
        ttk.Label(date_frame, text="To:").grid(row=0, column=2, padx=5)
        self.report_end_date = ttk.Entry(date_frame, width=15)
        self.report_end_date.insert(0, date.today().strftime('%Y-%m-%d'))
        self.report_end_date.grid(row=0, column=3, padx=5)
        
        ModernButton(date_frame, text="Generate Report", 
                    command=self.generate_report).grid(row=0, column=4, padx=5)
        
        # Report display
        report_display = tk.Text(self.reports_frame, wrap=tk.WORD, height=20, 
                                font=('Courier', 10))
        report_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.report_display = report_display
        
        # Don't generate report on startup - wait for user to click button
        initial_text = "Select a date range and click 'Generate Report' to view attendance statistics."
        self.report_display.insert(1.0, initial_text)
    
    def update_dashboard(self):
        """Update dashboard statistics"""
        # Total employees
        total_emp = self.db.get_total_employees()
        self.total_emp_card.winfo_children()[1].config(text=str(total_emp))
        
        # Today's attendance
        today_att = self.db.get_today_attendance_count()
        self.today_att_card.winfo_children()[1].config(text=str(today_att))
        
        # Departments
        depts = len(self.db.get_departments())
        self.dept_card.winfo_children()[1].config(text=str(depts))
        
        # This week attendance
        week_start = (date.today() - timedelta(days=date.today().weekday())).strftime('%Y-%m-%d')
        week_end = date.today().strftime('%Y-%m-%d')
        week_stats = self.db.get_attendance_stats(week_start, week_end)
        self.week_att_card.winfo_children()[1].config(text=str(week_stats['unique_employees']))
        
        # Recent activity
        for item in self.activity_tree.get_children():
            self.activity_tree.delete(item)
        
        records = self.db.get_attendance_records(limit=10)
        for record in records:
            # Handle both old and new schema
            # Old: (id, user_id, name, date, time, timestamp) - 6 columns
            # New: (id, employee_id, name, department, date, time, status, timestamp) - 8 columns
            try:
                if len(record) >= 8:
                    # New schema with all fields
                    self.activity_tree.insert("", tk.END, values=(
                        record[2], record[3] or "N/A", record[5], record[6] or "Present"
                    ))
                elif len(record) >= 6:
                    # Old schema or partial new schema
                    if len(record) == 6:
                        # Old: (id, user_id, name, date, time, timestamp)
                        self.activity_tree.insert("", tk.END, values=(
                            record[2], "N/A", record[4], "Present"
                        ))
                    else:
                        # Partial new schema
                        dept = record[3] if len(record) > 3 else "N/A"
                        time = record[5] if len(record) > 5 else record[4]
                        status = record[6] if len(record) > 6 else "Present"
                        self.activity_tree.insert("", tk.END, values=(
                            record[2], dept or "N/A", time, status
                        ))
            except Exception as e:
                print(f"Error displaying record: {e}, record: {record}")
    
    def start_preview(self):
        """Start camera preview with recognition"""
        if not self.camera.start_camera():
            self.camera_preview_label.config(text="Camera not available")
            return
        
        self.preview_running = True
        self.update_preview()
    
    def update_preview(self):
        """Update camera preview with face recognition"""
        if not self.preview_running:
            return
        
        frame = self.camera.read_frame()
        if frame is not None:
            self.current_frame = frame.copy()
            display_frame = frame.copy()
            
            # Detect faces
            face_locations = self.face_system.detect_faces(frame)
            
            # Auto-recognition if enabled
            if self.auto_recognition_var.get() and len(face_locations) > 0:
                recognition_result = self.face_system.recognize_face(frame)
                if recognition_result:
                    employee_id, distance = recognition_result
                    employee = self.db.get_employee(employee_id)
                    if employee:
                        self.last_recognized = employee
                        self.update_employee_info(employee)
                        self.recognition_status.config(text=f"✓ Recognized: {employee[2]}", 
                                                      foreground=COLORS['success'])
            
            # Draw face rectangles
            for top, right, bottom, left in face_locations:
                if self.last_recognized:
                    cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 3)
                    cv2.putText(display_frame, "Recognized", (left, top - 10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                else:
                    cv2.rectangle(display_frame, (left, top), (right, bottom), (255, 0, 0), 2)
            
            # Convert to PhotoImage
            frame_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            frame_pil = Image.fromarray(frame_rgb)
            frame_pil = frame_pil.resize((640, 480), Image.Resampling.LANCZOS)
            frame_tk = ImageTk.PhotoImage(image=frame_pil)
            
            self.camera_preview_label.config(image=frame_tk)
            self.camera_preview_label.image = frame_tk
        
        self.root.after(30, self.update_preview)
    
    def update_employee_info(self, employee):
        """Update employee information display"""
        info_text = f"""
Employee ID: {employee[1]}
Name: {employee[2]}
Email: {employee[3] or 'N/A'}
Department: {employee[5] or 'N/A'}
Position: {employee[6] or 'N/A'}
        """
        self.employee_info_label.config(text=info_text.strip())
    
    def mark_attendance_enhanced(self):
        """Enhanced attendance marking"""
        if self.last_recognized is None:
            messagebox.showwarning("No Employee Detected", 
                                 "Please position your face in the camera frame first.")
            return
        
        employee = self.last_recognized
        employee_id = employee[1]
        name = employee[2]
        department = employee[5] or ""
        
        # Mark attendance
        if self.db.mark_attendance(employee_id, name, department):
            messagebox.showinfo("Success", 
                              f"Attendance marked successfully for {name}!")
            self.last_recognized = None
            self.employee_info_label.config(text="No employee detected")
            self.recognition_status.config(text="Ready", foreground=COLORS['info'])
            self.update_dashboard()
            self.load_records()
        else:
            messagebox.showwarning("Already Marked", 
                                 f"Attendance already marked for {name} today.")
    
    def register_employee_enhanced(self):
        """Enhanced employee registration"""
        reg_window = tk.Toplevel(self.root)
        reg_window.title("Register New Employee")
        reg_window.geometry("500x600")
        reg_window.configure(bg=COLORS['bg'])
        
        # Form fields
        fields_frame = ttk.Frame(reg_window, padding=20)
        fields_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(fields_frame, text="Employee ID *", font=('Helvetica', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        emp_id_entry = ttk.Entry(fields_frame, width=30)
        emp_id_entry.grid(row=0, column=1, pady=5, padx=10)
        
        ttk.Label(fields_frame, text="Full Name *", font=('Helvetica', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        name_entry = ttk.Entry(fields_frame, width=30)
        name_entry.grid(row=1, column=1, pady=5, padx=10)
        
        ttk.Label(fields_frame, text="Email", font=('Helvetica', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=5)
        email_entry = ttk.Entry(fields_frame, width=30)
        email_entry.grid(row=2, column=1, pady=5, padx=10)
        
        ttk.Label(fields_frame, text="Phone", font=('Helvetica', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=5)
        phone_entry = ttk.Entry(fields_frame, width=30)
        phone_entry.grid(row=3, column=1, pady=5, padx=10)
        
        ttk.Label(fields_frame, text="Department", font=('Helvetica', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=5)
        dept_entry = ttk.Entry(fields_frame, width=30)
        dept_entry.grid(row=4, column=1, pady=5, padx=10)
        
        ttk.Label(fields_frame, text="Position", font=('Helvetica', 10, 'bold')).grid(row=5, column=0, sticky=tk.W, pady=5)
        position_entry = ttk.Entry(fields_frame, width=30)
        position_entry.grid(row=5, column=1, pady=5, padx=10)
        
        status_label = ttk.Label(reg_window, text="", foreground=COLORS['danger'])
        status_label.pack()
        
        def capture_and_register():
            employee_id = emp_id_entry.get().strip()
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            phone = phone_entry.get().strip()
            department = dept_entry.get().strip()
            position = position_entry.get().strip()
            
            if not employee_id or not name:
                status_label.config(text="Employee ID and Name are required!")
                return
            
            if self.db.get_employee(employee_id):
                status_label.config(text="Employee ID already exists!")
                return
            
            # Capture face
            if self.current_frame is None:
                status_label.config(text="No frame available. Please wait...")
                return
            
            # Save image
            image_path = os.path.join("user_images", f"{employee_id}.jpg")
            cv2.imwrite(image_path, self.current_frame)
            
            # Encode face
            encoding = self.face_system.encode_face(image_path)
            if encoding is None:
                status_label.config(text="No face detected! Please try again.")
                os.remove(image_path)
                return
            
            # Save encoding
            encoding_path = os.path.join("encodings", f"{employee_id}.pkl")
            if not self.face_system.save_encoding(employee_id, encoding):
                status_label.config(text="Failed to save face encoding.")
                return
            
            # Add to database
            if self.db.add_employee(employee_id, name, email, phone, department, position, 
                                  image_path, encoding_path):
                messagebox.showinfo("Success", f"Employee {name} registered successfully!")
                reg_window.destroy()
                self.load_employees()
                self.update_dashboard()
            else:
                status_label.config(text="Failed to register employee.")
        
        capture_btn = ModernButton(reg_window, text="📷 Capture & Register", 
                                  command=capture_and_register)
        capture_btn.pack(pady=20)
        
        ttk.Label(reg_window, text="Position face in camera and click Capture & Register",
                 font=('Helvetica', 9)).pack()
    
    def load_employees(self):
        """Load employees into tree"""
        for item in self.employee_tree.get_children():
            self.employee_tree.delete(item)
        
        employees = self.db.get_all_employees()
        for emp in employees:
            self.employee_tree.insert("", tk.END, values=emp[1:])
    
    def search_employees(self, event=None):
        """Search employees"""
        query = self.search_entry.get()
        if not query:
            self.load_employees()
            return
        
        for item in self.employee_tree.get_children():
            self.employee_tree.delete(item)
        
        employees = self.db.search_employees(query)
        for emp in employees:
            self.employee_tree.insert("", tk.END, values=emp[1:])
    
    def edit_employee(self):
        """Edit employee"""
        selected = self.employee_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an employee to edit.")
            return
        
        item = self.employee_tree.item(selected[0])
        employee_id = item['values'][0]
        employee = self.db.get_employee(employee_id)
        
        if not employee:
            messagebox.showerror("Error", "Employee not found.")
            return
        
        # Create edit window (similar to registration)
        messagebox.showinfo("Edit Employee", "Edit functionality - Similar to registration form")
        # Implementation similar to register_employee_enhanced
    
    def delete_employee(self):
        """Delete employee"""
        selected = self.employee_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an employee to delete.")
            return
        
        item = self.employee_tree.item(selected[0])
        employee_id = item['values'][0]
        name = item['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"Delete employee {name}?"):
            if self.db.delete_employee(employee_id):
                messagebox.showinfo("Success", "Employee deleted successfully.")
                self.load_employees()
                self.update_dashboard()
            else:
                messagebox.showerror("Error", "Failed to delete employee.")
    
    def load_records(self):
        """Load attendance records"""
        for item in self.records_tree.get_children():
            self.records_tree.delete(item)
        
        date_filter = self.record_date_entry.get().strip() or None
        dept_filter = self.record_dept_combo.get()
        dept_filter = None if dept_filter == 'All' else dept_filter
        
        records = self.db.get_attendance_records(date_filter=date_filter, department=dept_filter)
        for record in records:
            # Handle both old and new schema
            if len(record) >= 7:
                # New schema: (id, employee_id, name, department, date, time, status, timestamp)
                self.records_tree.insert("", tk.END, values=(
                    record[1], record[2], record[3] or "N/A", record[4], record[5], 
                    record[6] if len(record) > 6 else "Present"
                ))
            else:
                # Old schema: (id, user_id, name, date, time, timestamp)
                self.records_tree.insert("", tk.END, values=(
                    record[1], record[2], "N/A", record[3], record[4], "Present"
                ))
    
    def filter_records(self):
        """Filter attendance records"""
        self.load_records()
    
    def export_attendance_csv(self):
        """Export attendance records to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialdir="exports"
        )
        
        if not filename:
            return
        
        date_filter = self.record_date_entry.get().strip() or None
        dept_filter = self.record_dept_combo.get()
        dept_filter = None if dept_filter == 'All' else dept_filter
        
        records = self.db.get_attendance_records(date_filter=date_filter, department=dept_filter)
        
        with open(filename, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Employee ID', 'Name', 'Department', 'Date', 'Time', 'Status'])
            for record in records:
                if len(record) >= 7:
                    # New schema
                    writer.writerow([record[1], record[2], record[3] or "", record[4], record[5], 
                                   record[6] if len(record) > 6 else "Present"])
                else:
                    # Old schema
                    writer.writerow([record[1], record[2], "", record[3], record[4], "Present"])
        
        messagebox.showinfo("Success", f"Attendance records exported to {filename}")
    
    def generate_report(self):
        """Generate attendance report"""
        try:
            start_date = self.report_start_date.get()
            end_date = self.report_end_date.get()
            
            # Validate dates
            if not start_date or not end_date:
                report_text = "Please enter valid start and end dates."
                self.report_display.delete(1.0, tk.END)
                self.report_display.insert(1.0, report_text)
                return
            
            stats = self.db.get_attendance_stats(start_date, end_date)
            
            report_text = f"""
ATTENDANCE REPORT
{'=' * 50}
Period: {start_date} to {end_date}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

SUMMARY
{'=' * 50}
Total Attendance Records: {stats['total_records']}
Unique Employees: {stats['unique_employees']}

ATTENDANCE BY DEPARTMENT
{'=' * 50}
"""
            if stats['by_department']:
                for dept, count in stats['by_department'].items():
                    report_text += f"{dept}: {count} records\n"
            else:
                report_text += "No department data available.\n"
            
            self.report_display.delete(1.0, tk.END)
            self.report_display.insert(1.0, report_text)
        except Exception as e:
            error_text = f"Error generating report: {str(e)}\n\nPlease check your date format (YYYY-MM-DD) and try again."
            self.report_display.delete(1.0, tk.END)
            self.report_display.insert(1.0, error_text)
    
    def on_closing(self):
        """Handle window closing"""
        self.preview_running = False
        self.camera.stop_camera()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = AttendanceApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
