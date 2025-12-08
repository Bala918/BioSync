# BioSync - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Build the Application
```batch
# Simply run:
build.bat

# Or manually:
pip install -r requirements.txt
python setup.py build
```

### Step 2: Run the Application
```
Navigate to: build\exe.win-amd64-3.x\
Double-click: BioSync.exe
```

### Step 3: Configure & Use

#### A. Add Your Device
1. Click **"Add"** button
2. Enter device details:
   - Name: "Main Gate" 
   - IP: "192.168.1.100"
   - Port: "4370"
   - Log Type: "IN"
3. Click **"Save"**

#### B. Configure Cloud Server
1. Fill in cloud settings:
   - Host: Your server URL
   - Endpoint: API path
   - API Key: Your key
   - API Secret: Your secret
2. Click **"Save Settings"**

#### C. Use RUN Button (Manual Fetch)
1. Select date and time (e.g., yesterday 9:00 AM)
2. Click **"RUN"**
3. Check Logs tab for results

#### D. Setup Automated Schedule
1. Configure schedule (e.g., "0" minute, "9" hour for daily 9 AM)
2. Click **"Start Schedule"**
3. It will run automatically in background

## 📋 What Each File Does

| File | Purpose |
|------|---------|
| `biosync_app.py` | Main GUI application |
| `scheduler.py` | Automated background scheduler |
| `run_btn_scheduler.py` | Manual RUN button execution |
| `setup.py` | Build configuration |
| `build.bat` | One-click build script |
| `requirements.txt` | Python dependencies |

## ✅ Quick Test

1. **Build:** Run `build.bat` ✓
2. **Launch:** Open `BioSync.exe` ✓
3. **Add Device:** Click Add, fill details ✓
4. **Configure Cloud:** Enter API details ✓
5. **Test RUN:** Select time, click RUN ✓
6. **Check Logs:** Go to Logs tab ✓

## 🔑 Key Features

### Manual Execution (RUN Button)
- Select **any date/time** you want
- Fetches data **from that time onwards**
- Perfect for **historical data** retrieval
- One-time execution

### Automated Scheduling
- Runs on **cron schedule**
- Tracks **last fetch time** automatically
- Runs **silently in background**
- Continuous operation

## 📊 Understanding the Logs

**Attendance Fetched Till:**
- Shows last successful fetch time
- Updated by automated scheduler
- NOT updated by RUN button

**Success Log:**
- Shows successful executions
- Includes data fetched
- Auto-refreshes every 5 seconds

**Error Log:**
- Shows any errors
- Includes timestamps
- Helpful for troubleshooting

## ⚙️ Configuration File

Located at: `%USERPROFILE%\BioSync\config.json`

Contains:
- Device list
- Cloud settings
- Schedule configuration
- Last fetch times
- Logs

## 🐛 Troubleshooting

**RUN button doesn't work?**
- Check if `run_btn_scheduler.py` exists in build folder
- Verify device IP is accessible
- Check cloud endpoint is reachable

**Schedule not running?**
- Click "Start Schedule" first
- Check Windows Task Scheduler
- Look for "BioSyncScheduler" task

**No data fetched?**
- Verify device is online
- Check device port (default: 4370)
- Test device connectivity

## 📞 Support Files

- **README.md** - Full documentation
- **CHANGES.md** - What was fixed
- This guide - Quick start

## 🎯 Pro Tips

1. **Test with RUN button first** before setting up schedule
2. **Use past datetime** to test historical data fetch
3. **Check Logs tab** after each execution
4. **Save settings** before starting schedule
5. **Review config.json** for stored values

## 📦 Deployment

After successful build:
1. Copy entire `build\exe.win-amd64-3.x\` folder
2. Distribute to target machine
3. Run `BioSync.exe`
4. Configure devices and cloud
5. Done! 🎉

---

**Need help?** Check README.md for detailed documentation.
**Found issues?** Review CHANGES.md for what was fixed.
