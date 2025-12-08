import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import os
from datetime import datetime
import subprocess
import sys
from tkcalendar import DateEntry

class BioSyncApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BioSync - Attendance Management")
        self.root.geometry("900x750")
        self.root.resizable(True, True)
        
        # Data file path
        self.data_file = os.path.join(os.path.expanduser("~"), "BioSync", "config.json")
        self.ensure_data_directory()
        
        # Load existing data
        self.load_data()
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.settings_tab = ttk.Frame(self.notebook)
        self.logs_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.settings_tab, text='Settings')
        self.notebook.add(self.logs_tab, text='Logs')
        
        # Build Settings Tab
        self.build_settings_tab()
        
        # Build Logs Tab
        self.build_logs_tab()
        
    def ensure_data_directory(self):
        """Create BioSync directory in user's home folder"""
        data_dir = os.path.join(os.path.expanduser("~"), "BioSync")
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def load_data(self):
        """Load configuration and logs from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.devices = data.get('devices', [])
                    # Add default log_type to existing devices if not present
                    for device in self.devices:
                        if 'log_type' not in device:
                            device['log_type'] = 'IN'
                    self.cloud_config = data.get('cloud_config', {
                        'host': '',
                        'endpoint': '',
                        'api_key': '',
                        'api_secret': ''
                    })
                    self.scheduler_config = data.get('scheduler_config', {
                        'minute': '*',
                        'hour': '*',
                        'day': '*',
                        'month': '*',
                        'year': '*'
                    })
                    self.scheduled_datetime = data.get('scheduled_datetime', '')
                    self.attendance_fetched_till = data.get('attendance_fetched_till', '')
                    self.success_log = data.get('success_log', '')
                    self.error_log = data.get('error_log', '')
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load data: {str(e)}")
                self.initialize_default_data()
        else:
            self.initialize_default_data()
    
    def initialize_default_data(self):
        """Initialize with default empty data"""
        self.devices = []
        self.cloud_config = {
            'host': '',
            'endpoint': '',
            'api_key': '',
            'api_secret': ''
        }
        self.scheduler_config = {
            'minute': '*',
            'hour': '*',
            'day': '*',
            'month': '*',
            'year': '*'
        }
        self.scheduled_datetime = ''
        self.attendance_fetched_till = ''
        self.success_log = ''
        self.error_log = ''
    
    def save_data(self):
        """Save configuration and logs to JSON file"""
        data = {
            'devices': self.devices,
            'cloud_config': self.cloud_config,
            'scheduler_config': self.scheduler_config,
            'scheduled_datetime': self.scheduled_datetime,
            'attendance_fetched_till': self.attendance_fetched_till,
            'success_log': self.success_log,
            'error_log': self.error_log
        }
        try:
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data: {str(e)}")
    
    def build_settings_tab(self):
        """Build the Settings tab UI"""
        # Main frame with scrollbar
        main_frame = ttk.Frame(self.settings_tab)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # IP Section
        ip_frame = ttk.LabelFrame(main_frame, text="IP Details", padding=10)
        ip_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Create Treeview for devices with Log Type column
        columns = ('Device Name', 'IP', 'Port', 'Log Type')
        self.device_tree = ttk.Treeview(ip_frame, columns=columns, show='headings', height=5)
        
        # Configure column widths
        self.device_tree.heading('Device Name', text='Device Name')
        self.device_tree.column('Device Name', width=150)
        
        self.device_tree.heading('IP', text='IP')
        self.device_tree.column('IP', width=150)
        
        self.device_tree.heading('Port', text='Port')
        self.device_tree.column('Port', width=100)
        
        self.device_tree.heading('Log Type', text='Log Type')
        self.device_tree.column('Log Type', width=120)
        
        self.device_tree.pack(fill='both', expand=True)
        
        # Load existing devices
        self.refresh_device_tree()
        
        # Button frame for Add, Edit, Delete
        button_frame = ttk.Frame(ip_frame)
        button_frame.pack(pady=(5, 0))
        
        add_btn = ttk.Button(button_frame, text="Add", command=self.add_device)
        add_btn.pack(side='left', padx=5)
        
        edit_btn = ttk.Button(button_frame, text="Edit", command=self.edit_device)
        edit_btn.pack(side='left', padx=5)
        
        delete_btn = ttk.Button(button_frame, text="Delete", command=self.delete_device)
        delete_btn.pack(side='left', padx=5)
        
        # Datetime Picker Section (under IP Details)
        datetime_frame = ttk.Frame(ip_frame)
        datetime_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Label(datetime_frame, text="Select Date & Time:").pack(side='left', padx=(0, 5))
        
        # Date picker
        self.date_picker = DateEntry(datetime_frame, width=12, background='darkblue',
                                     foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        
        # Set initial date if previously saved
        if self.scheduled_datetime:
            try:
                saved_dt = datetime.strptime(self.scheduled_datetime, '%Y-%m-%d %H:%M:%S')
                self.date_picker.set_date(saved_dt.date())
            except:
                pass
        
        self.date_picker.pack(side='left', padx=5)
        
        # Time picker - Hour
        ttk.Label(datetime_frame, text="Time:").pack(side='left', padx=(10, 5))
        
        self.hour_spinbox = ttk.Spinbox(datetime_frame, from_=0, to=23, width=5, format='%02.0f')
        
        # Set initial hour if previously saved
        if self.scheduled_datetime:
            try:
                saved_dt = datetime.strptime(self.scheduled_datetime, '%Y-%m-%d %H:%M:%S')
                self.hour_spinbox.set(saved_dt.hour)
            except:
                self.hour_spinbox.set(0)
        else:
            self.hour_spinbox.set(0)
        
        self.hour_spinbox.pack(side='left', padx=2)
        
        ttk.Label(datetime_frame, text=":").pack(side='left')
        
        # Time picker - Minute
        self.minute_spinbox = ttk.Spinbox(datetime_frame, from_=0, to=59, width=5, format='%02.0f')
        
        # Set initial minute if previously saved
        if self.scheduled_datetime:
            try:
                saved_dt = datetime.strptime(self.scheduled_datetime, '%Y-%m-%d %H:%M:%S')
                self.minute_spinbox.set(saved_dt.minute)
            except:
                self.minute_spinbox.set(0)
        else:
            self.minute_spinbox.set(0)
        
        self.minute_spinbox.pack(side='left', padx=2)
        
        ttk.Label(datetime_frame, text=":").pack(side='left')
        
        # Time picker - Second
        self.second_spinbox = ttk.Spinbox(datetime_frame, from_=0, to=59, width=5, format='%02.0f')
        
        # Set initial second if previously saved
        if self.scheduled_datetime:
            try:
                saved_dt = datetime.strptime(self.scheduled_datetime, '%Y-%m-%d %H:%M:%S')
                self.second_spinbox.set(saved_dt.second)
            except:
                self.second_spinbox.set(0)
        else:
            self.second_spinbox.set(0)
        
        self.second_spinbox.pack(side='left', padx=2)
        
        # Run button
        run_btn = ttk.Button(datetime_frame, text="RUN", command=self.run_task)
        run_btn.pack(side='left', padx=10)
        
        # Cloud Server Section
        cloud_frame = ttk.LabelFrame(main_frame, text="Cloud Server Settings", padding=10)
        cloud_frame.pack(fill='x', pady=(0, 10))
        
        # Host
        host_row = ttk.Frame(cloud_frame)
        host_row.pack(fill='x', pady=2)
        ttk.Label(host_row, text="Host:", width=15).pack(side='left')
        self.host_entry = ttk.Entry(host_row)
        self.host_entry.pack(side='left', fill='x', expand=True, padx=5)
        self.host_entry.insert(0, self.cloud_config.get('host', ''))
        
        # Endpoint
        endpoint_row = ttk.Frame(cloud_frame)
        endpoint_row.pack(fill='x', pady=2)
        ttk.Label(endpoint_row, text="Endpoint:", width=15).pack(side='left')
        self.endpoint_entry = ttk.Entry(endpoint_row)
        self.endpoint_entry.pack(side='left', fill='x', expand=True, padx=5)
        self.endpoint_entry.insert(0, self.cloud_config.get('endpoint', ''))
        
        # API Key
        api_key_row = ttk.Frame(cloud_frame)
        api_key_row.pack(fill='x', pady=2)
        ttk.Label(api_key_row, text="API Key:", width=15).pack(side='left')
        self.api_key_entry = ttk.Entry(api_key_row)
        self.api_key_entry.pack(side='left', fill='x', expand=True, padx=5)
        self.api_key_entry.insert(0, self.cloud_config.get('api_key', ''))
        
        # API Secret
        api_secret_row = ttk.Frame(cloud_frame)
        api_secret_row.pack(fill='x', pady=2)
        ttk.Label(api_secret_row, text="API Secret:", width=15).pack(side='left')
        self.api_secret_entry = ttk.Entry(api_secret_row, show='*')
        self.api_secret_entry.pack(side='left', fill='x', expand=True, padx=5)
        self.api_secret_entry.insert(0, self.cloud_config.get('api_secret', ''))
        
        # Scheduler Section
        scheduler_frame = ttk.LabelFrame(main_frame, text="Scheduler Configuration (Cron Format)", padding=10)
        scheduler_frame.pack(fill='x', pady=(0, 10))
        
        # Info label
        info_label = ttk.Label(scheduler_frame, 
                              text="Format: Use * for 'every' or specific values (e.g., 30 for minute 30)",
                              font=('Arial', 9, 'italic'))
        info_label.pack(anchor='w', pady=(0, 5))
        
        # Minute
        minute_row = ttk.Frame(scheduler_frame)
        minute_row.pack(fill='x', pady=2)
        ttk.Label(minute_row, text="Minute:", width=10).pack(side='left')
        self.minute_entry = ttk.Entry(minute_row, width=10)
        self.minute_entry.pack(side='left', padx=5)
        self.minute_entry.insert(0, self.scheduler_config.get('minute', '*'))
        ttk.Label(minute_row, text="(0-59 or *)", font=('Arial', 9, 'italic')).pack(side='left')
        
        # Hour
        hour_row = ttk.Frame(scheduler_frame)
        hour_row.pack(fill='x', pady=2)
        ttk.Label(hour_row, text="Hour:", width=10).pack(side='left')
        self.hour_entry = ttk.Entry(hour_row, width=10)
        self.hour_entry.pack(side='left', padx=5)
        self.hour_entry.insert(0, self.scheduler_config.get('hour', '*'))
        ttk.Label(hour_row, text="(0-23 or *)", font=('Arial', 9, 'italic')).pack(side='left')
        
        # Day
        day_row = ttk.Frame(scheduler_frame)
        day_row.pack(fill='x', pady=2)
        ttk.Label(day_row, text="Day:", width=10).pack(side='left')
        self.day_entry = ttk.Entry(day_row, width=10)
        self.day_entry.pack(side='left', padx=5)
        self.day_entry.insert(0, self.scheduler_config.get('day', '*'))
        ttk.Label(day_row, text="(1-31 or *)", font=('Arial', 9, 'italic')).pack(side='left')
        
        # Month
        month_row = ttk.Frame(scheduler_frame)
        month_row.pack(fill='x', pady=2)
        ttk.Label(month_row, text="Month:", width=10).pack(side='left')
        self.month_entry = ttk.Entry(month_row, width=10)
        self.month_entry.pack(side='left', padx=5)
        self.month_entry.insert(0, self.scheduler_config.get('month', '*'))
        ttk.Label(month_row, text="(1-12 or *)", font=('Arial', 9, 'italic')).pack(side='left')
        
        # Year
        year_row = ttk.Frame(scheduler_frame)
        year_row.pack(fill='x', pady=2)
        ttk.Label(year_row, text="Year:", width=10).pack(side='left')
        self.year_entry = ttk.Entry(year_row, width=10)
        self.year_entry.pack(side='left', padx=5)
        self.year_entry.insert(0, self.scheduler_config.get('year', '*'))
        ttk.Label(year_row, text="(* for every year)", font=('Arial', 9, 'italic')).pack(side='left')
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=10)
        
        save_btn = ttk.Button(button_frame, text="Save Settings", command=self.save_settings)
        save_btn.pack(side='left', padx=5)
        
        start_btn = ttk.Button(button_frame, text="Start Schedule", command=self.start_schedule)
        start_btn.pack(side='left', padx=5)
        
        stop_btn = ttk.Button(button_frame, text="Stop Schedule", command=self.stop_schedule)
        stop_btn.pack(side='left', padx=5)
    
    def refresh_device_tree(self):
        """Refresh the device tree display"""
        for item in self.device_tree.get_children():
            self.device_tree.delete(item)
        
        for device in self.devices:
            self.device_tree.insert('', 'end', values=(
                device.get('name', ''),
                device.get('ip', ''),
                device.get('port', ''),
                device.get('log_type', 'IN')
            ))
    
    def add_device(self):
        """Add a new device"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Device")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Name
        name_frame = ttk.Frame(dialog)
        name_frame.pack(fill='x', padx=20, pady=5)
        ttk.Label(name_frame, text="Device Name:", width=15).pack(side='left')
        name_entry = ttk.Entry(name_frame)
        name_entry.pack(side='left', fill='x', expand=True)
        
        # IP
        ip_frame = ttk.Frame(dialog)
        ip_frame.pack(fill='x', padx=20, pady=5)
        ttk.Label(ip_frame, text="IP Address:", width=15).pack(side='left')
        ip_entry = ttk.Entry(ip_frame)
        ip_entry.pack(side='left', fill='x', expand=True)
        
        # Port
        port_frame = ttk.Frame(dialog)
        port_frame.pack(fill='x', padx=20, pady=5)
        ttk.Label(port_frame, text="Port:", width=15).pack(side='left')
        port_entry = ttk.Entry(port_frame)
        port_entry.pack(side='left', fill='x', expand=True)
        port_entry.insert(0, "4370")
        
        # Log Type
        log_type_frame = ttk.Frame(dialog)
        log_type_frame.pack(fill='x', padx=20, pady=5)
        ttk.Label(log_type_frame, text="Log Type:", width=15).pack(side='left')
        log_type_var = tk.StringVar(value="IN")
        log_type_combo = ttk.Combobox(log_type_frame, textvariable=log_type_var, 
                                      values=["IN", "OUT", "BOTH"], state='readonly')
        log_type_combo.pack(side='left', fill='x', expand=True)
        
        def save_device():
            name = name_entry.get().strip()
            ip = ip_entry.get().strip()
            port = port_entry.get().strip()
            log_type = log_type_var.get()
            
            if not name or not ip or not port:
                messagebox.showerror("Error", "All fields are required!")
                return
            
            try:
                port = int(port)
            except ValueError:
                messagebox.showerror("Error", "Port must be a number!")
                return
            
            self.devices.append({
                'name': name,
                'ip': ip,
                'port': str(port),
                'log_type': log_type
            })
            self.save_data()
            self.refresh_device_tree()
            dialog.destroy()
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill='x', padx=20, pady=20)
        ttk.Button(button_frame, text="Save", command=save_device).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side='left', padx=5)
    
    def edit_device(self):
        """Edit selected device"""
        selected = self.device_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a device to edit!")
            return
        
        item_id = selected[0]
        index = self.device_tree.index(item_id)
        device = self.devices[index]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Device")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Name
        name_frame = ttk.Frame(dialog)
        name_frame.pack(fill='x', padx=20, pady=5)
        ttk.Label(name_frame, text="Device Name:", width=15).pack(side='left')
        name_entry = ttk.Entry(name_frame)
        name_entry.pack(side='left', fill='x', expand=True)
        name_entry.insert(0, device['name'])
        
        # IP
        ip_frame = ttk.Frame(dialog)
        ip_frame.pack(fill='x', padx=20, pady=5)
        ttk.Label(ip_frame, text="IP Address:", width=15).pack(side='left')
        ip_entry = ttk.Entry(ip_frame)
        ip_entry.pack(side='left', fill='x', expand=True)
        ip_entry.insert(0, device['ip'])
        
        # Port
        port_frame = ttk.Frame(dialog)
        port_frame.pack(fill='x', padx=20, pady=5)
        ttk.Label(port_frame, text="Port:", width=15).pack(side='left')
        port_entry = ttk.Entry(port_frame)
        port_entry.pack(side='left', fill='x', expand=True)
        port_entry.insert(0, device['port'])
        
        # Log Type
        log_type_frame = ttk.Frame(dialog)
        log_type_frame.pack(fill='x', padx=20, pady=5)
        ttk.Label(log_type_frame, text="Log Type:", width=15).pack(side='left')
        log_type_var = tk.StringVar(value=device.get('log_type', 'IN'))
        log_type_combo = ttk.Combobox(log_type_frame, textvariable=log_type_var, 
                                      values=["IN", "OUT", "BOTH"], state='readonly')
        log_type_combo.pack(side='left', fill='x', expand=True)
        
        def update_device():
            name = name_entry.get().strip()
            ip = ip_entry.get().strip()
            port = port_entry.get().strip()
            log_type = log_type_var.get()
            
            if not name or not ip or not port:
                messagebox.showerror("Error", "All fields are required!")
                return
            
            try:
                port = int(port)
            except ValueError:
                messagebox.showerror("Error", "Port must be a number!")
                return
            
            self.devices[index] = {
                'name': name,
                'ip': ip,
                'port': str(port),
                'log_type': log_type
            }
            self.save_data()
            self.refresh_device_tree()
            dialog.destroy()
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill='x', padx=20, pady=20)
        ttk.Button(button_frame, text="Update", command=update_device).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side='left', padx=5)
    
    def delete_device(self):
        """Delete selected device"""
        selected = self.device_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a device to delete!")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this device?"):
            item_id = selected[0]
            index = self.device_tree.index(item_id)
            del self.devices[index]
            self.save_data()
            self.refresh_device_tree()
    
    def build_logs_tab(self):
        """Build the Logs tab UI"""
        logs_frame = ttk.Frame(self.logs_tab)
        logs_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Attendance Fetched Till
        attendance_frame = ttk.LabelFrame(logs_frame, text="Attendance Fetched Till", padding=10)
        attendance_frame.pack(fill='x', pady=(0, 10))
        
        self.attendance_fetched_entry = ttk.Entry(attendance_frame, state='readonly')
        self.attendance_fetched_entry.pack(fill='x')
        self.attendance_fetched_entry.config(state='normal')
        self.attendance_fetched_entry.insert(0, self.attendance_fetched_till)
        self.attendance_fetched_entry.config(state='readonly')
        
        # Success Log
        success_frame = ttk.LabelFrame(logs_frame, text="Success Log", padding=10)
        success_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        self.success_log_text = scrolledtext.ScrolledText(success_frame, height=10, state='disabled')
        self.success_log_text.pack(fill='both', expand=True)
        self.success_log_text.config(state='normal')
        self.success_log_text.insert('1.0', self.success_log)
        self.success_log_text.config(state='disabled')
        
        # Error Log
        error_frame = ttk.LabelFrame(logs_frame, text="Error Log", padding=10)
        error_frame.pack(fill='both', expand=True)
        
        self.error_log_text = scrolledtext.ScrolledText(error_frame, height=10, state='disabled')
        self.error_log_text.pack(fill='both', expand=True)
        self.error_log_text.config(state='normal')
        self.error_log_text.insert('1.0', self.error_log)
        self.error_log_text.config(state='disabled')
        
        # Refresh button
        refresh_btn = ttk.Button(logs_frame, text="Refresh Logs", command=self.refresh_logs)
        refresh_btn.pack(pady=10)
        
        # Auto-refresh logs every 5 seconds
        self.refresh_logs_from_file()
    
    def run_task(self):
        """Execute the run_btn_scheduler.py when RUN button is clicked"""
        try:
            # Get selected date and time
            selected_date = self.date_picker.get_date()
            selected_hour = int(self.hour_spinbox.get())
            selected_minute = int(self.minute_spinbox.get())
            selected_second = int(self.second_spinbox.get())
            
            # Combine into datetime
            selected_datetime = datetime(
                selected_date.year,
                selected_date.month,
                selected_date.day,
                selected_hour,
                selected_minute,
                selected_second
            )
            
            # Format as string
            self.scheduled_datetime = selected_datetime.strftime('%Y-%m-%d %H:%M:%S')
            
            # Save to config file
            self.save_data()
            
            messagebox.showinfo("Task Started", 
                f"Task execution started at:\n{self.scheduled_datetime}\n\nDatetime saved to config file.")
            
            # Get the path to the RUN button executable/script
            if getattr(sys, 'frozen', False):
                # Running as compiled executable - use RunButton.exe
                app_dir = os.path.dirname(sys.executable)
                scheduler_exe = os.path.join(app_dir, "RunButton.exe")
                
                if os.path.exists(scheduler_exe):
                    # Execute the compiled RunButton.exe
                    subprocess.Popen([scheduler_exe], 
                                   creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
                    print(f"Running task: {scheduler_exe}")
                else:
                    messagebox.showerror("Error", 
                        f"Could not find RunButton.exe at:\n{scheduler_exe}\n\n"
                        "Please ensure the file is in the same directory as the application.")
            else:
                # Running as script (development mode) - use Python to run the script
                app_dir = os.path.dirname(os.path.abspath(__file__))
                scheduler_script = os.path.join(app_dir, "run_btn_scheduler.py")
                
                if os.path.exists(scheduler_script):
                    # Run the script using Python
                    import platform
                    if platform.system() == 'Windows':
                        # Windows: Run hidden
                        startupinfo = subprocess.STARTUPINFO()
                        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                        subprocess.Popen([sys.executable, scheduler_script], 
                                       startupinfo=startupinfo)
                    else:
                        # Linux/Mac: Run normally
                        subprocess.Popen([sys.executable, scheduler_script])
                    print(f"Running task scheduler: {scheduler_script}")
                else:
                    messagebox.showerror("Error", 
                        f"Could not find run_btn_scheduler.py at:\n{scheduler_script}\n\n"
                        "Please ensure the file is in the same directory as the application.")
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid time value: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to run task: {str(e)}")
    
    def save_settings(self):
        """Save all settings"""
        self.cloud_config = {
            'host': self.host_entry.get().strip(),
            'endpoint': self.endpoint_entry.get().strip(),
            'api_key': self.api_key_entry.get().strip(),
            'api_secret': self.api_secret_entry.get().strip()
        }
        
        self.scheduler_config = {
            'minute': self.minute_entry.get().strip(),
            'hour': self.hour_entry.get().strip(),
            'day': self.day_entry.get().strip(),
            'month': self.month_entry.get().strip(),
            'year': self.year_entry.get().strip()
        }
        
        self.save_data()
        messagebox.showinfo("Success", "Settings saved successfully!")
    
    def start_schedule(self,runbtn=None):
        """Start the scheduled task using Windows Task Scheduler"""
        try:
            # Save current settings first
            self.save_settings()
            
            # Get the path to the scheduler executable
            if runbtn:
                scheduler_exe = runbtn
            else:
                if getattr(sys, 'frozen', False):
                    # Running as compiled executable
                    app_dir = os.path.dirname(sys.executable)
                    scheduler_exe = os.path.join(app_dir, "BioSyncScheduler.exe")
                else:
                    # Running as script (development mode)
                    app_dir = os.path.dirname(os.path.abspath(__file__))
                    scheduler_exe = os.path.join(app_dir, "scheduler.py")
            
            # Convert cron to Windows Task Scheduler format
            minute = self.minute_entry.get().strip()
            hour = self.hour_entry.get().strip()
            
            # Create Windows Task using schtasks
            task_name = "BioSyncScheduler"
            
            # Delete existing task if any
            subprocess.run(['schtasks', '/Delete', '/TN', task_name, '/F'], 
                         capture_output=True, shell=True)
            
            # Determine schedule based on cron values
            # The /RU SYSTEM makes it run in background without showing windows
            if minute == '*' and hour == '*':
                # Run every minute
                if getattr(sys, 'frozen', False):
                    schedule_cmd = ['schtasks', '/Create', '/TN', task_name, 
                                  '/TR', f'"{scheduler_exe}"', '/SC', 'MINUTE', '/MO', '1', 
                                  '/RL', 'HIGHEST', '/F']
                else:
                    schedule_cmd = ['schtasks', '/Create', '/TN', task_name, 
                                  '/TR', f'"{sys.executable}" "{scheduler_exe}"', '/SC', 'MINUTE', '/MO', '1',
                                  '/RL', 'HIGHEST', '/F']
            elif minute != '*' and hour == '*':
                # Run every hour at specific minute
                if getattr(sys, 'frozen', False):
                    schedule_cmd = ['schtasks', '/Create', '/TN', task_name, 
                                  '/TR', f'"{scheduler_exe}"', '/SC', 'HOURLY', 
                                  '/ST', f'00:{minute.zfill(2)}', '/RL', 'HIGHEST', '/F']
                else:
                    schedule_cmd = ['schtasks', '/Create', '/TN', task_name, 
                                  '/TR', f'"{sys.executable}" "{scheduler_exe}"', '/SC', 'HOURLY',
                                  '/ST', f'00:{minute.zfill(2)}', '/RL', 'HIGHEST', '/F']
            elif minute != '*' and hour != '*':
                # Run daily at specific time
                if getattr(sys, 'frozen', False):
                    schedule_cmd = ['schtasks', '/Create', '/TN', task_name, 
                                  '/TR', f'"{scheduler_exe}"', '/SC', 'DAILY', 
                                  '/ST', f'{hour.zfill(2)}:{minute.zfill(2)}', '/RL', 'HIGHEST', '/F']
                else:
                    schedule_cmd = ['schtasks', '/Create', '/TN', task_name, 
                                  '/TR', f'"{sys.executable}" "{scheduler_exe}"', '/SC', 'DAILY',
                                  '/ST', f'{hour.zfill(2)}:{minute.zfill(2)}', '/RL', 'HIGHEST', '/F']
            else:
                # Default: run every hour
                if getattr(sys, 'frozen', False):
                    schedule_cmd = ['schtasks', '/Create', '/TN', task_name, 
                                  '/TR', f'"{scheduler_exe}"', '/SC', 'HOURLY', '/RL', 'HIGHEST', '/F']
                else:
                    schedule_cmd = ['schtasks', '/Create', '/TN', task_name, 
                                  '/TR', f'"{sys.executable}" "{scheduler_exe}"', '/SC', 'HOURLY',
                                  '/RL', 'HIGHEST', '/F']
            
            result = subprocess.run(schedule_cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                messagebox.showinfo("Success", 
                    "Schedule started successfully!\n\n"
                    "The scheduler will run silently in the background.\n"
                    "The app will NOT open automatically.\n"
                    "Check the Logs tab to see execution results.")
            else:
                messagebox.showerror("Error", f"Failed to create schedule:\n{result.stderr}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start schedule: {str(e)}")
    
    def stop_schedule(self):
        """Stop the scheduled task"""
        try:
            task_name = "BioSyncScheduler"
            result = subprocess.run(['schtasks', '/Delete', '/TN', task_name, '/F'], 
                                  capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                messagebox.showinfo("Success", "Schedule stopped successfully!")
            else:
                messagebox.showwarning("Warning", "No active schedule found or failed to stop.")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to stop schedule: {str(e)}")
    
    def refresh_logs(self):
        """Refresh the logs display"""
        # Update Attendance Fetched Till
        self.attendance_fetched_entry.config(state='normal')
        self.attendance_fetched_entry.delete(0, tk.END)
        self.attendance_fetched_entry.insert(0, self.attendance_fetched_till)
        self.attendance_fetched_entry.config(state='readonly')
        
        # Update Success Log
        self.success_log_text.config(state='normal')
        self.success_log_text.delete('1.0', tk.END)
        self.success_log_text.insert('1.0', self.success_log)
        self.success_log_text.config(state='disabled')
        
        # Update Error Log
        self.error_log_text.config(state='normal')
        self.error_log_text.delete('1.0', tk.END)
        self.error_log_text.insert('1.0', self.error_log)
        self.error_log_text.config(state='disabled')
        
        # Schedule auto-refresh every 5 seconds
        self.root.after(5000, self.refresh_logs_from_file)
    
    def refresh_logs_from_file(self):
        """Refresh logs from file (for when scheduler updates them)"""
        self.load_data()
        self.refresh_logs()

def main():
    root = tk.Tk()
    app = BioSyncApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
