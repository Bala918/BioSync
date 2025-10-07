import sys
from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but some modules need help
build_exe_options = {
    "packages": ["tkinter", "json", "os", "datetime", "subprocess"],
    "include_files": [
        ("scheduler.py", "scheduler.py")
    ],
    "excludes": ["matplotlib", "numpy", "scipy"],
}

# Base for Windows GUI application (no console window)
base = None
if sys.platform == "win32":
    base = "Win32GUI"

setup(
    name="BioSync",
    version="1.0",
    description="BioSync - Biometric Attendance Sync Application",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "biosync_app.py",
            base=base,
            target_name="BioSync.exe",
            icon=None,  # You can add icon path here: icon="icon.ico"
            shortcut_name="BioSync",
            shortcut_dir="DesktopFolder",
        )
    ],
)