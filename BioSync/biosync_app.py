import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import os
from datetime import datetime
import subprocess
import sys

class BioSyncApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BioSync - Attendance Management")
        self.root.geometry("900x700")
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
        self.attendance_fetched_till = ''
        self.success_log = ''
        self.error_log = ''
    
    def save_data(self):
        """Save configuration and logs to JSON file"""
        data = {
            'devices': self.devices,
            'cloud_config': self.cloud_config,
            'scheduler_config': self.scheduler_config,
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
        
        # Create Treeview for devices
        columns = ('Device Name', 'IP', 'Port')
        self.device_tree = ttk.Treeview(ip_frame, columns=columns, show='headings', height=5)
        
        for col in columns:
            self.device_tree.heading(col, text=col)
            self.device_tree.column(col, width=150)
        
        self.device_tree.pack(fill='both', expand=True)
        
        # Load existing devices
        self.refresh_device_tree()
        
        # Add button
        add_btn = ttk.Button(ip_frame, text="ADD", command=self.add_device)
        add_btn.pack(pady=(5, 0))
        
        # Cloud Server Section
        cloud_frame = ttk.LabelFrame(main_frame, text="Cloud Server", padding=10)
        cloud_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(cloud_frame, text="Host:").grid(row=0, column=0, sticky='w', pady=5)
        self.host_entry = ttk.Entry(cloud_frame, width=40)
        self.host_entry.grid(row=0, column=1, sticky='ew', pady=5, padx=(5, 0))
        self.host_entry.insert(0, self.cloud_config.get('host', ''))
        
        ttk.Label(cloud_frame, text="End Point:").grid(row=1, column=0, sticky='w', pady=5)
        self.endpoint_entry = ttk.Entry(cloud_frame, width=40)
        self.endpoint_entry.grid(row=1, column=1, sticky='ew', pady=5, padx=(5, 0))
        self.endpoint_entry.insert(0, self.cloud_config.get('endpoint', ''))
        
        ttk.Label(cloud_frame, text="API Key:").grid(row=2, column=0, sticky='w', pady=5)
        self.api_key_entry = ttk.Entry(cloud_frame, width=40)
        self.api_key_entry.grid(row=2, column=1, sticky='ew', pady=5, padx=(5, 0))
        self.api_key_entry.insert(0, self.cloud_config.get('api_key', ''))
        
        ttk.Label(cloud_frame, text="API Secret:").grid(row=3, column=0, sticky='w', pady=5)
        self.api_secret_entry = ttk.Entry(cloud_frame, width=40, show='*')
        self.api_secret_entry.grid(row=3, column=1, sticky='ew', pady=5, padx=(5, 0))
        self.api_secret_entry.insert(0, self.cloud_config.get('api_secret', ''))
        
        cloud_frame.columnconfigure(1, weight=1)
        
        # Scheduler Section
        scheduler_frame = ttk.LabelFrame(main_frame, text="Cron Scheduler", padding=10)
        scheduler_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(scheduler_frame, text="Minute:").grid(row=0, column=0, sticky='w', pady=5)
        self.minute_entry = ttk.Entry(scheduler_frame, width=15)
        self.minute_entry.grid(row=0, column=1, sticky='w', pady=5, padx=(5, 20))
        self.minute_entry.insert(0, self.scheduler_config.get('minute', '*'))
        
        ttk.Label(scheduler_frame, text="Hour:").grid(row=0, column=2, sticky='w', pady=5)
        self.hour_entry = ttk.Entry(scheduler_frame, width=15)
        self.hour_entry.grid(row=0, column=3, sticky='w', pady=5, padx=(5, 0))
        self.hour_entry.insert(0, self.scheduler_config.get('hour', '*'))
        
        ttk.Label(scheduler_frame, text="Day:").grid(row=1, column=0, sticky='w', pady=5)
        self.day_entry = ttk.Entry(scheduler_frame, width=15)
        self.day_entry.grid(row=1, column=1, sticky='w', pady=5, padx=(5, 20))
        self.day_entry.insert(0, self.scheduler_config.get('day', '*'))
        
        ttk.Label(scheduler_frame, text="Month:").grid(row=1, column=2, sticky='w', pady=5)
        self.month_entry = ttk.Entry(scheduler_frame, width=15)
        self.month_entry.grid(row=1, column=3, sticky='w', pady=5, padx=(5, 0))
        self.month_entry.insert(0, self.scheduler_config.get('month', '*'))
        
        ttk.Label(scheduler_frame, text="Year:").grid(row=2, column=0, sticky='w', pady=5)
        self.year_entry = ttk.Entry(scheduler_frame, width=15)
        self.year_entry.grid(row=2, column=1, sticky='w', pady=5, padx=(5, 0))
        self.year_entry.insert(0, self.scheduler_config.get('year', '*'))
        
        # Scheduler buttons
        button_frame = ttk.Frame(scheduler_frame)
        button_frame.grid(row=3, column=0, columnspan=4, pady=(10, 0))
        
        self.start_btn = ttk.Button(button_frame, text="Start Schedule", command=self.start_schedule)
        self.start_btn.pack(side='left', padx=5)
        
        self.stop_btn = ttk.Button(button_frame, text="Stop Schedule", command=self.stop_schedule)
        self.stop_btn.pack(side='left', padx=5)
        
        # Save Settings Button
        save_btn = ttk.Button(main_frame, text="Save Settings", command=self.save_settings)
        save_btn.pack(pady=(10, 0))
    
    def build_logs_tab(self):
        """Build the Logs tab UI"""
        main_frame = ttk.Frame(self.logs_tab)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Attendance Fetched Till
        ttk.Label(main_frame, text="Attendance Fetched Till:").pack(anchor='w', pady=(0, 5))
        self.attendance_fetched_entry = ttk.Entry(main_frame, state='readonly', width=50)
        self.attendance_fetched_entry.pack(fill='x', pady=(0, 15))
        
        # Success Log
        ttk.Label(main_frame, text="Success Log:").pack(anchor='w', pady=(0, 5))
        self.success_log_text = scrolledtext.ScrolledText(main_frame, height=12, state='disabled')
        self.success_log_text.pack(fill='both', expand=True, pady=(0, 15))
        
        # Error Log
        ttk.Label(main_frame, text="Error Log:").pack(anchor='w', pady=(0, 5))
        self.error_log_text = scrolledtext.ScrolledText(main_frame, height=8, state='disabled')
        self.error_log_text.pack(fill='both', expand=True)
        
        # Refresh logs display
        self.refresh_logs()
    
    def refresh_device_tree(self):
        """Refresh the device tree with current data"""
        for item in self.device_tree.get_children():
            self.device_tree.delete(item)
        
        for device in self.devices:
            self.device_tree.insert('', 'end', values=(device['name'], device['ip'], device['port']))
    
    def add_device(self):
        """Add a new device"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Device")
        dialog.geometry("300x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Device Name:").pack(pady=(10, 5))
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.pack(pady=(0, 10))
        
        ttk.Label(dialog, text="IP Address:").pack(pady=(0, 5))
        ip_entry = ttk.Entry(dialog, width=30)
        ip_entry.pack(pady=(0, 10))
        
        ttk.Label(dialog, text="Port:").pack(pady=(0, 5))
        port_entry = ttk.Entry(dialog, width=30)
        port_entry.pack(pady=(0, 10))
        
        def save_device():
            name = name_entry.get().strip()
            ip = ip_entry.get().strip()
            port = port_entry.get().strip()
            
            if not name or not ip or not port:
                messagebox.showwarning("Warning", "All fields are required!")
                return
            
            self.devices.append({'name': name, 'ip': ip, 'port': port})
            self.refresh_device_tree()
            self.save_data()
            dialog.destroy()
        
        ttk.Button(dialog, text="Save", command=save_device).pack(pady=10)
    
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
    
    def start_schedule(self):
        """Start the scheduled task using Windows Task Scheduler"""
        try:
            # Save current settings first
            self.save_settings()
            
            # Get the path to the scheduler executable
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