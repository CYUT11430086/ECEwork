# setup.py
import os
import sys
import shutil
from cx_Freeze import setup, Executable

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# Python 安裝目錄下的 tcl 資料夾（你現在是 D:\PYTHon\tcl）
TCL_SRC = os.path.join(sys.base_prefix, "tcl")
TCL_SLIM = os.path.join(PROJECT_DIR, "_tcl_slim")

def make_slim_tcl():
    if os.path.exists(TCL_SLIM):
        shutil.rmtree(TCL_SLIM)
    shutil.copytree(
        TCL_SRC,
        TCL_SLIM,
        ignore=shutil.ignore_patterns("demos", "demo")
    )

make_slim_tcl()

build_exe_options = {
    "packages": ["tkinter"],
    "include_files": [(TCL_SLIM, "tcl")],
}

executables = [
    Executable(
        "md_gui_editor.py",
        base="gui",
        target_name="MarkdownTool.exe",
        shortcut_name="MarkdownTool",
        shortcut_dir="ProgramMenuFolder",
    )
]

setup(
    name="MarkdownTool",
    version="1.0.0",
    description="Markdown GUI Editor",
    options={
        "build_exe": build_exe_options,
        "bdist_msi": {"all_users": False},
    },
    executables=executables,
)
