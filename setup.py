import sys
import subprocess
import os

def install_dependencies():
    """Install required packages if missing"""
    required_packages = ['cx-Freeze']
    
    print("Checking dependencies...")
    for package in required_packages:
        try:
            __import__(package.replace('-', '_').lower())
            print(f"✓ {package} is already installed")
        except ImportError:
            print(f"✗ {package} not found. Installing...")
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
                print(f"✓ {package} installed successfully")
            except subprocess.CalledProcessError:
                print(f"✗ Failed to install {package}. Please install manually: pip install {package}")
                sys.exit(1)

# Install dependencies first
install_dependencies()

# Now import cx_Freeze
from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but some modules need help
build_exe_options = {
    "packages": ["tkinter", "json", "os", "datetime", "subprocess", "sys", "zk", "requests"],
    "include_files": [
        ("scheduler.py", "scheduler.py"),
        ("run_btn_scheduler.py", "run_btn_scheduler.py")
    ],
    "excludes": ["matplotlib", "numpy", "scipy", "pandas", "PIL"],
}

# Base for Windows GUI application (no console window for main app)
base_gui = "Win32GUI" if sys.platform == "win32" else None

# Base for console application (for scheduler - runs silently)
base_console = None

setup(
    name="BioSync",
    version="1.0.0",
    description="BioSync - Biometric Attendance Sync Application",
    options={"build_exe": build_exe_options},
    executables=[
        # Main GUI application
        Executable(
            "biosync_app.py",
            base=base_gui,
            target_name="BioSync.exe",
            icon=None,  # You can add icon path here: icon="icon.ico"
            shortcut_name="BioSync",
            shortcut_dir="DesktopFolder",
        ),
        # Automated Scheduler (runs silently in background via Task Scheduler)
        Executable(
            "scheduler.py",
            base=base_console,
            target_name="BioSyncScheduler.exe",
        ),
        # RUN Button Executor (runs silently when RUN button is clicked)
        Executable(
            "run_btn_scheduler.py",
            base=base_console,
            target_name="RunButton.exe",
        )
    ],
)

print("\n" + "="*60)
print("BUILD COMPLETE!")
print("="*60)
print("\nNext Steps:")
print("1. Navigate to: build\\exe.win-amd64-3.x\\")
print("2. Run BioSync.exe to start the application")
print("3. A desktop shortcut should be created automatically")
print("\nBuilt Executables:")
print("  - BioSync.exe ................. Main GUI Application")
print("  - BioSyncScheduler.exe ........ Automated Scheduler")
print("  - RunButton.exe ............... RUN Button Executor")
print("\nThe scheduler and RUN button will run silently in the background!")
print("="*60)
