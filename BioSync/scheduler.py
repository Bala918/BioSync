import json
import os
from datetime import datetime
import sys
from zk import ZK, const
from datetime import datetime, timedelta


def data_fetch():
    """
    Phase 1: Fetch data function
    Sets current date/time in Attendance Fetched Till and Success Log
    Runs silently in background without opening UI
    """
    data_file = os.path.join(os.path.expanduser("~"), "BioSync", "config.json")
    
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(data_file), exist_ok=True)
        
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
                # IP address of your device
        filtered_data = []
        for device in data["devices"]:
            device_ip = device[ip]
            port = device[port]

            zk = ZK(device_ip, port=port, timeout=10)  # increase timeout
            conn = None

            try:
                print("Connecting to device...")
                conn = zk.connect()
                print("Connected:", conn)
                
                conn.disable_device()

                print("Fetching attendance logs...")
                attendance = conn.get_attendance()
                
                if data.get('attendance_fetched_till'):
                    date_obj = datetime.strptime(data['attendance_fetched_till'], "%Y-%m-%d %H:%M:%S")                
                for att in attendance:
                    if date_obj
                        if date_obj < att.timestamp :
                            filtered_data.append({"UserID": att.user_id, "Timestamp": att.timestamp, "Status": att.status})
                        else:
                            filtered_data.append({"UserID": att.user_id, "Timestamp": att.timestamp, "Status": att.status})
                    else:
                        filtered_data.append({"UserID": att.user_id, "Timestamp": att.timestamp, "Status": att.status})
                conn.enable_device()


            except Exception as e:
                print("Process failed:", e)
            finally:
                if conn:
                    conn.disconnect()

    
        # Get current datetime
        
        
        # Update Attendance Fetched Till with latest datetime
        data['attendance_fetched_till'] = current_datetime
        
        # Append to Success Log (keep history)
        log_entry = f"[{filtered_data}] Data fetch executed successfully\n"
        data['success_log'] = log_entry
        
        # Save updated data back to file
        with open(data_file, 'w') as f:
            json.dump(data, f, indent=4)
        
        # Create a log file for debugging (optional)
        log_file = os.path.join(os.path.expanduser("~"), "BioSync", "scheduler.log")
        with open(log_file, 'a') as f:
            f.write(f"{current_datetime} - Data fetch completed successfully\n")
        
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
            
            # Also log to file
            log_file = os.path.join(os.path.expanduser("~"), "BioSync", "scheduler.log")
            with open(log_file, 'a') as f:
                f.write(f"{error_datetime} - ERROR: {str(e)}\n")
        except:
            pass

if __name__ == "__main__":
    data_fetch()
    # Exit immediately without opening any UI
    sys.exit(0)