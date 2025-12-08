# BioSync - Biometric Attendance Sync Application

## Overview
BioSync is a Windows desktop application that syncs biometric attendance data from ZKTeco devices to cloud servers. It features automated scheduling and manual execution capabilities.

## Key Features

### 1. Device Management
- Add multiple biometric devices with IP, Port, and Log Type (IN/OUT/BOTH)
- Edit and delete device configurations
- Store all configurations in `~/BioSync/config.json`

### 2. Manual Execution (RUN Button)
- Select specific date and time
- Click "RUN" button to execute `run_btn_scheduler.py`
- Fetches attendance data from the selected datetime onwards
- Sends data to configured cloud endpoint

### 3. Automated Scheduling
- Configure cron-style schedules (minute, hour, day, month, year)
- Uses Windows Task Scheduler for background execution
- Runs `scheduler.py` silently without opening UI
- Tracks last fetch time automatically

### 4. Cloud Integration
- Configure cloud server endpoint
- API key and secret authentication
- Automatic data push via REST API

### 5. Logging System
- Success logs with timestamps
- Error logs for troubleshooting
- Attendance fetched till tracking
- Auto-refresh every 5 seconds

## File Structure

```
BioSync/
│
├── biosync_app.py          # Main GUI application
├── scheduler.py            # Automated scheduler script
├── run_btn_scheduler.py    # Manual RUN button script
├── setup.py                # Build configuration
│
└── ~/BioSync/              # User data directory
    ├── config.json         # Configuration and logs
    └── scheduler.log       # Detailed execution logs
```

## Installation & Build Instructions

### Prerequisites
1. Python 3.8 or higher
2. Required Python packages:
   ```bash
   pip install tkinter tkcalendar pyzk requests
   ```

### Building the Executable

1. **Place all files in the same directory:**
   - biosync_app.py
   - scheduler.py
   - run_btn_scheduler.py
   - setup.py

2. **Run the build command:**
   ```bash
   python setup.py build
   ```

3. **The setup script will:**
   - Check and install cx-Freeze if needed
   - Build the application
   - Create executables in `build/exe.win-amd64-3.x/` directory

4. **Output files:**
   - `BioSync.exe` - Main application with GUI
   - `BioSyncScheduler.exe` - Automated scheduler
   - `run_btn_scheduler.py` - Included for RUN button functionality
   - All dependencies bundled

### Installation
1. Navigate to `build/exe.win-amd64-3.x/`
2. Run `BioSync.exe`
3. A desktop shortcut will be created automatically

## Usage Guide

### Initial Setup

1. **Configure Devices:**
   - Click "Add" button in IP Details section
   - Enter Device Name, IP Address, Port (default: 4370)
   - Select Log Type: IN, OUT, or BOTH
   - Click "Save"

2. **Configure Cloud Server:**
   - Enter Host URL
   - Enter API Endpoint
   - Enter API Key
   - Enter API Secret
   - Click "Save Settings"

### Manual Execution (RUN Button)

1. **Select Date & Time:**
   - Use the date picker to select a date
   - Use time spinboxes to set hour, minute, second
   - This datetime determines from when to fetch attendance data

2. **Click RUN:**
   - Saves the selected datetime to config
   - Executes `run_btn_scheduler.py`
   - Fetches all attendance records after the selected datetime
   - Sends data to cloud server

3. **Check Results:**
   - Go to "Logs" tab
   - View success/error messages
   - Check "Attendance Fetched Till" field

### Automated Scheduling

1. **Configure Schedule (Cron Format):**
   - Minute: 0-59 or * (every minute)
   - Hour: 0-23 or * (every hour)
   - Day: 1-31 or * (every day)
   - Month: 1-12 or * (every month)
   - Year: * (every year)

2. **Examples:**
   - Every hour: `Minute: 0, Hour: *, Rest: *`
   - Daily at 9 AM: `Minute: 0, Hour: 9, Rest: *`
   - Every 30 minutes: `Minute: */30, Hour: *, Rest: *`

3. **Start Schedule:**
   - Click "Start Schedule"
   - Windows Task Scheduler will run in background
   - No UI window will open during execution

4. **Stop Schedule:**
   - Click "Stop Schedule"
   - Removes task from Windows Task Scheduler

## Key Differences: scheduler.py vs run_btn_scheduler.py

### scheduler.py (Automated)
- Used by Windows Task Scheduler
- Updates `attendance_fetched_till` field after each run
- Fetches data from last fetch time onwards
- Runs continuously on schedule

### run_btn_scheduler.py (Manual)
- Triggered by RUN button
- Uses `scheduled_datetime` from date/time picker (Line 48)
- Fetches data from user-selected datetime
- Does NOT update `attendance_fetched_till`
- Allows historical data fetching

## Configuration File

Location: `%USERPROFILE%\BioSync\config.json`

Structure:
```json
{
    "devices": [
        {
            "name": "Main Entrance",
            "ip": "192.168.1.100",
            "port": "4370",
            "log_type": "IN"
        }
    ],
    "cloud_config": {
        "host": "https://your-server.com",
        "endpoint": "/api/attendance",
        "api_key": "your_key",
        "api_secret": "your_secret"
    },
    "scheduler_config": {
        "minute": "*",
        "hour": "*",
        "day": "*",
        "month": "*",
        "year": "*"
    },
    "scheduled_datetime": "2024-01-15 09:00:00",
    "attendance_fetched_till": "2024-01-15 17:30:00",
    "success_log": "Last execution details...",
    "error_log": "Any errors encountered..."
}
```

## API Payload Format

Data sent to cloud server:
```json
{
    "message": "[{\"UserID\": \"123\", \"Timestamp\": \"2024-01-15 09:00:00\", \"Status\": 1, \"log_type\": \"IN\"}]"
}
```

Headers:
```
Authorization: token api_key:api_secret
Content-Type: application/json
```

## Troubleshooting

### Build Issues
- Ensure all files are in the same directory
- Check Python version (3.8+)
- Verify all dependencies are installed
- Run as Administrator if permission errors occur

### Runtime Issues
- Check device IP and port connectivity
- Verify cloud server endpoint is accessible
- Review error logs in Logs tab
- Check `~/BioSync/scheduler.log` for detailed logs

### Task Scheduler Issues
- Ensure "Start Schedule" was clicked
- Check Windows Task Scheduler for "BioSyncScheduler" task
- Verify task is enabled and not failed
- Run BioSync as Administrator for scheduler permissions

### RUN Button Not Working
- Verify `run_btn_scheduler.py` exists in application directory
- Check date/time selection is valid
- Review error logs for specific issues
- Ensure devices and cloud config are saved

## Important Notes

1. **First Run:** The RUN button uses the datetime picker to determine from when to fetch data
2. **Automated Runs:** The scheduler uses the last `attendance_fetched_till` value
3. **Data Duplication:** Running both manual and automated schedules may fetch duplicate data
4. **Network:** Ensure devices and cloud server are accessible from the machine
5. **Permissions:** Some features may require Administrator privileges on Windows

## Support

For issues or questions:
1. Check the Logs tab for error messages
2. Review `~/BioSync/scheduler.log`
3. Verify network connectivity to devices and cloud server
4. Ensure correct API credentials

## Version
1.0.0

## License
Proprietary - All rights reserved
