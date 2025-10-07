import json
import os
from datetime import datetime

def data_fetch():
    """
    Phase 1: Fetch data function
    Sets current date/time in Attendance Fetched Till and Success Log
    """
    data_file = os.path.join(os.path.expanduser("~"), "BioSync", "config.json")
    
    try:
        # Load existing data
        if os.path.exists(data_file):
            with open(data_file, 'r') as f:
                data = json.load(f)
        else:
            data = {
                'devices': [],
                'cloud_config': {},
                'scheduler_config': {},
                'attendance_fetched_till': '',
                'success_log': '',
                'error_log': ''
            }
        
        # Get current datetime
        current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Update Attendance Fetched Till
        data['attendance_fetched_till'] = current_datetime
        
        # Update Success Log
        log_entry = f"[{current_datetime}] Data fetch executed successfully\n"
        data['success_log'] = data.get('success_log', '') + log_entry
        
        # Save updated data
        with open(data_file, 'w') as f:
            json.dump(data, f, indent=4)
        
        print(f"Data fetch completed at {current_datetime}")
        
    except Exception as e:
        # Log error
        error_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            if os.path.exists(data_file):
                with open(data_file, 'r') as f:
                    data = json.load(f)
            else:
                data = {'error_log': ''}
            
            error_entry = f"[{error_datetime}] ERROR: {str(e)}\n"
            data['error_log'] = data.get('error_log', '') + error_entry
            
            with open(data_file, 'w') as f:
                json.dump(data, f, indent=4)
        except:
            pass
        
        print(f"Error during data fetch: {str(e)}")

if __name__ == "__main__":
    data_fetch()