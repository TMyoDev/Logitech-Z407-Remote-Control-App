from cx_Freeze import Executable, setup

build_exe_options = {
    "packages": ["asyncio", "bleak", "customtkinter", "tkinter"],
    "include_files": ["logi_logo.ico"],
    "build_exe": "build_output",
}

setup(
    name="Z407 Remote",
    version="1.1.0",
    description="Logitech Z407 Remote Control App",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "main.py",
            base="gui",
            target_name="Z407 Remote.exe",
            icon="logi_logo.ico",
        )
    ],
)
