# md_gui_editor.py
from __future__ import annotations

import os
import tkinter as tk
from tkinter import filedialog, messagebox


class MarkdownEditor(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Markdown 小工具")
        self.geometry("900x600")

        self.current_path: str | None = None
        self.dirty = False  # 是否有未儲存變更

        self._build_ui()
        self._bind_events()
        self._update_title()

    def _build_ui(self) -> None:
        # ===== Menu =====
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="開新檔", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="開啟...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="儲存", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="另存為...", command=self.save_as_file, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="離開", command=self.on_close)
        menubar.add_cascade(label="檔案", menu=file_menu)

        self.config(menu=menubar)

        # ===== Toolbar =====
        toolbar = tk.Frame(self, bd=1, relief=tk.RAISED)
        tk.Button(toolbar, text="開新檔", command=self.new_file).pack(side=tk.LEFT, padx=4, pady=4)
        tk.Button(toolbar, text="開啟", command=self.open_file).pack(side=tk.LEFT, padx=4, pady=4)
        tk.Button(toolbar, text="儲存", command=self.save_file).pack(side=tk.LEFT, padx=4, pady=4)
        tk.Button(toolbar, text="另存為", command=self.save_as_file).pack(side=tk.LEFT, padx=4, pady=4)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        # ===== Text + Scrollbar =====
        main = tk.Frame(self)
        main.pack(fill=tk.BOTH, expand=True)

        self.text = tk.Text(main, wrap=tk.WORD, undo=True)
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(main, command=self.text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text.config(yscrollcommand=scrollbar.set)

        # ===== Status bar =====
        self.status = tk.StringVar(value="就緒")
        status_bar = tk.Label(self, textvariable=self.status, anchor="w")
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def _bind_events(self) -> None:
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # 快捷鍵
        self.bind("<Control-n>", lambda e: self.new_file())
        self.bind("<Control-o>", lambda e: self.open_file())
        self.bind("<Control-s>", lambda e: self.save_file())
        self.bind("<Control-S>", lambda e: self.save_as_file())  # Ctrl+Shift+S（某些系統）
        self.bind("<Control-Shift-s>", lambda e: self.save_as_file())

        # 內容變動偵測
        self.text.bind("<<Modified>>", self._on_modified)

    def _on_modified(self, _event=None) -> None:
        if self.text.edit_modified():
            self.dirty = True
            self._update_title()
            self.text.edit_modified(False)

    def _update_title(self) -> None:
        name = os.path.basename(self.current_path) if self.current_path else "未命名.md"
        star = " *" if self.dirty else ""
        self.title(f"Markdown 小工具 - {name}{star}")

    def _confirm_discard_if_dirty(self) -> bool:
        if not self.dirty:
            return True
        ans = messagebox.askyesnocancel("尚未儲存", "檔案尚未儲存，是否要先儲存？\nYes=儲存 / No=不儲存 / Cancel=取消")
        if ans is None:  # Cancel
            return False
        if ans:  # Yes
            return self.save_file()
        return True  # No

    def new_file(self) -> None:
        if not self._confirm_discard_if_dirty():
            return
        self.text.delete("1.0", tk.END)
        self.current_path = None
        self.dirty = False
        self.status.set("已建立新檔")
        self._update_title()

    def open_file(self) -> None:
        if not self._confirm_discard_if_dirty():
            return

        path = filedialog.askopenfilename(
            title="開啟 Markdown 檔案",
            filetypes=[("Markdown", "*.md"), ("Text", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = f.read()
        except OSError as e:
            messagebox.showerror("開啟失敗", f"無法開啟檔案：\n{path}\n\n錯誤：{e}")
            return

        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", data)
        self.current_path = path
        self.dirty = False
        self.status.set(f"已開啟：{path}")
        self._update_title()

    def save_file(self) -> bool:
        if not self.current_path:
            return self.save_as_file()

        return self._write_to_path(self.current_path)

    def save_as_file(self) -> bool:
        path = filedialog.asksaveasfilename(
            title="另存為 Markdown",
            defaultextension=".md",
            initialfile="未命名.md",
            filetypes=[("Markdown", "*.md"), ("All files", "*.*")]
        )
        if not path:
            return False

        ok = self._write_to_path(path)
        if ok:
            self.current_path = path
            self._update_title()
        return ok

    def _write_to_path(self, path: str) -> bool:
        data = self.text.get("1.0", tk.END)
        try:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(data)
        except OSError as e:
            messagebox.showerror("儲存失敗", f"無法寫入檔案：\n{path}\n\n錯誤：{e}")
            return False

        self.dirty = False
        self.status.set(f"已儲存：{path}")
        self._update_title()
        return True

    def on_close(self) -> None:
        if not self._confirm_discard_if_dirty():
            return
        self.destroy()


if __name__ == "__main__":
    app = MarkdownEditor()
    app.mainloop()
