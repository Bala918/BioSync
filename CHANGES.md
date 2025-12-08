# BioSync - Key Changes and Fixes

## Summary
Updated the BioSync application to properly execute `run_btn_scheduler.py` when the RUN button is clicked, with proper path resolution for both development and compiled modes.

## Files Modified/Created

### 1. biosync_app.py (UPDATED)
**Key Changes:**
- **Line 508-530:** Completely rewrote the `run_task()` method
- **Removed:** Hardcoded path to run_btn_scheduler.py
- **Added:** Dynamic path resolution that works in both:
  - Development mode (running as .py script)
  - Compiled mode (running as .exe)
  
**New Logic:**
```python
# Get the path to run_btn_scheduler.py
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    app_dir = os.path.dirname(sys.executable)
    scheduler_script = os.path.join(app_dir, "run_btn_scheduler.py")
else:
    # Running as script (development mode)
    app_dir = os.path.dirname(os.path.abspath(__file__))
    scheduler_script = os.path.join(app_dir, "run_btn_scheduler.py")
```

**Execution Method:**
- Uses `subprocess.Popen()` instead of `subprocess.run()`
- Adds `CREATE_NO_WINDOW` flag on Windows to run silently
- Properly handles errors with clear error messages

### 2. setup.py (UPDATED)
**Key Changes:**
- **Line 17:** Added `run_btn_scheduler.py` to include_files list
```python
"include_files": [
    ("scheduler.py", "scheduler.py"),
    ("run_btn_scheduler.py", "run_btn_scheduler.py")  # NEW
],
```
- **Line 9:** Added required packages: "zk", "requests"
- **Updated build messages** to reflect RUN button functionality

### 3. run_btn_scheduler.py (EXISTING - NO CHANGES)
**Important Note:**
- Line 48: Uses `scheduled_datetime` field (not `attendance_fetched_till`)
- This is correct for manual RUN button execution
- Allows fetching historical data from user-selected datetime

### 4. scheduler.py (EXISTING - NO CHANGES)
**Important Note:**
- Uses `attendance_fetched_till` field
- This is correct for automated scheduling
- Tracks last successful fetch automatically

## How It Works

### RUN Button Flow:
1. User selects date and time in the UI
2. User clicks "RUN" button
3. `run_task()` method is called
4. Selected datetime is saved to `scheduled_datetime` in config.json
5. Application locates `run_btn_scheduler.py` in the same directory
6. Executes the script in a separate process (silently on Windows)
7. `run_btn_scheduler.py` reads `scheduled_datetime` from config
8. Fetches attendance data from that datetime onwards
9. Sends data to cloud server
10. Logs success/error in config.json

### File Locations After Build:
```
build/exe.win-amd64-3.x/
├── BioSync.exe                    (Main application)
├── BioSyncScheduler.exe           (Automated scheduler)
├── run_btn_scheduler.py           (RUN button script - INCLUDED NOW)
├── scheduler.py                   (Automated script)
└── [other dependencies...]
```

## Testing Checklist

### Before Building:
- [ ] All 4 files in same directory (biosync_app.py, scheduler.py, run_btn_scheduler.py, setup.py)
- [ ] requirements.txt dependencies installed
- [ ] Python 3.8+ installed

### After Building:
- [ ] BioSync.exe runs and opens GUI
- [ ] Can add/edit/delete devices
- [ ] Can save cloud configuration
- [ ] Date/time picker works
- [ ] RUN button executes without errors
- [ ] run_btn_scheduler.py exists in build directory
- [ ] Logs update after RUN button click
- [ ] Automated schedule can start/stop

### Testing RUN Button:
1. Configure at least one device
2. Configure cloud server settings
3. Select a past date/time (e.g., yesterday)
4. Click RUN button
5. Check Logs tab for success/error messages
6. Verify data sent to cloud server

## Common Issues Fixed

### Issue 1: Hardcoded Path
**Before:**
```python
subprocess.run([sys.executable, "C:/Users/USER/Downloads/BioSync-master/..."])
```
**After:**
```python
# Dynamic path resolution based on execution mode
```

### Issue 2: run_btn_scheduler.py Not Included in Build
**Before:**
- Only scheduler.py was included
- RUN button would fail in compiled mode
**After:**
- Both scripts included in build
- RUN button works in both dev and compiled modes

### Issue 3: No Error Handling
**Before:**
- No check if file exists
- Generic error messages
**After:**
- Checks if file exists before execution
- Clear error message with file path if not found

## Build Instructions

### Quick Build (Windows):
```batch
# Run the build script
build.bat
```

### Manual Build:
```batch
# Install dependencies
pip install -r requirements.txt

# Build the application
python setup.py build

# Navigate to output
cd build\exe.win-amd64-3.x\

# Run the application
BioSync.exe
```

## Developer Notes

### Path Resolution Strategy:
The application uses `getattr(sys, 'frozen', False)` to detect if it's running as:
- **Script (.py):** `frozen = False` → Use `__file__` directory
- **Executable (.exe):** `frozen = True` → Use `sys.executable` directory

### Why subprocess.Popen vs subprocess.run:
- `Popen`: Non-blocking, returns immediately
- `run`: Blocking, waits for completion
- RUN button uses `Popen` to avoid freezing the GUI
- Uses `CREATE_NO_WINDOW` flag to run silently on Windows

### scheduled_datetime vs attendance_fetched_till:
- **scheduled_datetime:** User-selected datetime for manual RUN
- **attendance_fetched_till:** Auto-tracked last fetch time for scheduler
- Both stored in config.json but used differently

## Version History

### v1.0.0 (Current)
- Fixed RUN button execution
- Added run_btn_scheduler.py to build
- Dynamic path resolution
- Improved error handling
- Added comprehensive documentation

## Next Steps

After building:
1. Test RUN button functionality
2. Test automated scheduling
3. Verify cloud data transmission
4. Check logs for any errors
5. Deploy to production if all tests pass
