"""
MarkItDown GUI - Convert files to Markdown with a beautiful desktop interface.

INSTALLATION:
    pip install customtkinter markitdown[all]

USAGE:
    python markitdown_gui.py

SUPPORTED FORMATS:
    .docx .pptx .xlsx .xls .msg .pdf .epub .ipynb
    .jpg .jpeg .png .wav .mp3 .m4a .mp4
    .html .htm .csv .json .jsonl .xml .rss .atom .txt .md .zip
"""

import os
import sys
import json
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from datetime import datetime

try:
    import customtkinter as ctk
except ImportError:
    print("Error: customtkinter is not installed.")
    print("Install it with: pip install customtkinter")
    sys.exit(1)

try:
    from markitdown import MarkItDown
except ImportError:
    MarkItDown = None

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SUPPORTED_EXTENSIONS = {
    ".docx", ".pptx", ".xlsx", ".xls", ".msg", ".pdf", ".epub", ".ipynb",
    ".jpg", ".jpeg", ".png", ".wav", ".mp3", ".m4a", ".mp4",
    ".html", ".htm", ".csv", ".json", ".jsonl", ".xml", ".rss", ".atom",
    ".txt", ".md", ".zip",
}

FILE_FILTERS = [
    ("All Supported", " ".join(f"*{ext}" for ext in sorted(SUPPORTED_EXTENSIONS))),
    ("Office Files", "*.docx *.pptx *.xlsx *.xls *.msg"),
    ("Documents", "*.pdf *.epub *.ipynb *.txt *.md *.zip"),
    ("Images", "*.jpg *.jpeg *.png"),
    ("Audio / Video", "*.wav *.mp3 *.m4a *.mp4"),
    ("Web & Data", "*.html *.htm *.csv *.json *.jsonl *.xml *.rss *.atom"),
    ("All Files", "*.*"),
]

PREVIEW_LIMIT = 400

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _check_markitdown():
    """Return True if markitdown is available, else show dialog and return False."""
    if MarkItDown is not None:
        return True
    messagebox.showerror(
        "Missing Dependency",
        "The 'markitdown' library is not installed.\n\n"
        "Install it with:\n"
        "    pip install markitdown[all]\n\n"
        "Then restart the application.",
    )
    return False


def _convert_single(file_path: str, output_dir: str, overwrite: bool) -> tuple[str, str | None]:
    """
    Convert one file to markdown.
    Returns (output_path, error_or_None).
    """
    src = Path(file_path)
    out_name = src.stem + ".md"
    out_path = Path(output_dir) / out_name

    if out_path.exists() and not overwrite:
        base = src.stem
        counter = 1
        while out_path.exists():
            out_name = f"{base}_{counter}.md"
            out_path = Path(output_dir) / out_name
            counter += 1

    try:
        md = MarkItDown()
        result = md.convert(str(src))
        out_path.write_text(result.text_content, encoding="utf-8")
        return (str(out_path), None)
    except Exception as exc:
        return (str(out_path), str(exc))


# ---------------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------------


class MarkItDownApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("MarkItDown — File to Markdown Converter")
        self.geometry("1100x680")
        self.minsize(900, 550)

        # State
        self.file_queue: list[str] = []  # full paths
        self.conversion_log: list[dict] = []  # {file, status, preview, output, error}
        self._converting = False

        # -------------------------------------------------------------------
        # Layout: 2-column grid
        # -------------------------------------------------------------------
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # -------------------------------------------------------------------
        # LEFT FRAME — Queue + Options + Convert
        # -------------------------------------------------------------------
        left_frame = ctk.CTkFrame(self, corner_radius=12)
        left_frame.grid(row=0, column=0, padx=12, pady=12, sticky="nsew")
        left_frame.grid_rowconfigure(1, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)

        # -- Queue header --
        queue_header = ctk.CTkLabel(left_frame, text="File Queue", font=ctk.CTkFont(size=18, weight="bold"))
        queue_header.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="w")

        # -- File listbox --
        self.listbox_frame = ctk.CTkFrame(left_frame, corner_radius=8)
        self.listbox_frame.grid(row=1, column=0, padx=16, pady=4, sticky="nsew")
        self.listbox_frame.grid_columnconfigure(0, weight=1)
        self.listbox_frame.grid_rowconfigure(0, weight=1)

        self.listbox = tk.Listbox(
            self.listbox_frame,
            selectmode=tk.EXTENDED,
            activestyle="none",
            font=("Consolas", 11),
            bg="transparent",
            bd=0,
            highlightthickness=0,
        )
        self.listbox.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")

        # Scrollbar for listbox
        scrollbar = tk.Scrollbar(
            self.listbox_frame,
            orient=tk.VERTICAL,
            command=self.listbox.yview,
        )
        scrollbar.grid(row=0, column=1, pady=8, sticky="ns")
        self.listbox.configure(yscrollcommand=scrollbar.set)

        # -- Queue action buttons --
        queue_btns = ctk.CTkFrame(left_frame, fg_color="transparent")
        queue_btns.grid(row=2, column=0, padx=16, pady=8, sticky="ew")
        queue_btns.grid_columnconfigure((0, 1, 2), weight=1)

        self.btn_add = ctk.CTkButton(queue_btns, text="+ Add Files", command=self._add_files)
        self.btn_add.grid(row=0, column=0, padx=4, sticky="ew")

        self.btn_remove = ctk.CTkButton(queue_btns, text="Remove Selected", command=self._remove_selected)
        self.btn_remove.grid(row=0, column=1, padx=4, sticky="ew")

        self.btn_clear = ctk.CTkButton(queue_btns, text="Clear All", command=self._clear_all)
        self.btn_clear.grid(row=0, column=2, padx=4, sticky="ew")

        # -- Separator --
        sep1 = ctk.CTkFrame(left_frame, height=2, fg_color=("gray75", "gray30"))
        sep1.grid(row=3, column=0, padx=16, pady=12, sticky="ew")

        # -- Options panel --
        opts_label = ctk.CTkLabel(left_frame, text="Options", font=ctk.CTkFont(size=16, weight="bold"))
        opts_label.grid(row=4, column=0, padx=16, pady=(0, 8), sticky="w")

        self.opts_frame = ctk.CTkFrame(left_frame, corner_radius=8)
        self.opts_frame.grid(row=5, column=0, padx=16, pady=4, sticky="ew")
        self.opts_frame.grid_columnconfigure(1, weight=1)

        # Output folder
        ctk.CTkLabel(self.opts_frame, text="Output folder:").grid(row=0, column=0, padx=(12, 8), pady=10, sticky="w")
        self.output_var = tk.StringVar(value="(same as source)")
        self.output_entry = ctk.CTkEntry(self.opts_frame, textvariable=self.output_var, state="readonly")
        self.output_entry.grid(row=0, column=1, padx=4, pady=10, sticky="ew")
        self.btn_browse = ctk.CTkButton(self.opts_frame, text="Browse", width=70, command=self._browse_output)
        self.btn_browse.grid(row=0, column=2, padx=(4, 12), pady=10)

        # Checkboxes
        self.overwrite_var = tk.BooleanVar(value=False)
        self.chk_overwrite = ctk.CTkCheckBox(self.opts_frame, text="Overwrite existing .md files", variable=self.overwrite_var)
        self.chk_overwrite.grid(row=1, column=0, columnspan=3, padx=12, pady=(0, 6), sticky="w")

        self.open_folder_var = tk.BooleanVar(value=True)
        self.chk_open = ctk.CTkCheckBox(self.opts_frame, text="Open output folder when done", variable=self.open_folder_var)
        self.chk_open.grid(row=2, column=0, columnspan=3, padx=12, pady=(0, 10), sticky="w")

        # -- Separator --
        sep2 = ctk.CTkFrame(left_frame, height=2, fg_color=("gray75", "gray30"))
        sep2.grid(row=6, column=0, padx=16, pady=12, sticky="ew")

        # -- Convert button + progress --
        convert_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        convert_frame.grid(row=7, column=0, padx=16, pady=(0, 16), sticky="ew")
        convert_frame.grid_columnconfigure(0, weight=1)

        self.btn_convert = ctk.CTkButton(
            convert_frame,
            text="Convert All",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=40,
            command=self._start_conversion,
        )
        self.btn_convert.grid(row=0, column=0, padx=4, pady=4, sticky="ew")

        self.progress = ctk.CTkProgressBar(convert_frame)
        self.progress.grid(row=1, column=0, padx=4, pady=(4, 0), sticky="ew")
        self.progress.set(0)

        self.status_label = ctk.CTkLabel(convert_frame, text="Ready", font=ctk.CTkFont(size=12))
        self.status_label.grid(row=2, column=0, padx=4, pady=(6, 0), sticky="w")

        # -------------------------------------------------------------------
        # RIGHT FRAME — Preview / Log
        # -------------------------------------------------------------------
        right_frame = ctk.CTkFrame(self, corner_radius=12)
        right_frame.grid(row=0, column=1, padx=12, pady=12, sticky="nsew")
        right_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        # -- Log header --
        log_header = ctk.CTkLabel(right_frame, text="Conversion Log & Preview", font=ctk.CTkFont(size=18, weight="bold"))
        log_header.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="w")

        # -- Log text area --
        self.log_frame = ctk.CTkFrame(right_frame, corner_radius=8)
        self.log_frame.grid(row=1, column=0, padx=16, pady=4, sticky="nsew")
        self.log_frame.grid_columnconfigure(0, weight=1)
        self.log_frame.grid_rowconfigure(0, weight=1)

        self.log_text = tk.Text(
            self.log_frame,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=("Consolas", 11),
            bg="transparent",
            bd=0,
            highlightthickness=0,
        )
        self.log_text.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")

        log_scroll = tk.Scrollbar(
            self.log_frame,
            orient=tk.VERTICAL,
            command=self.log_text.yview,
        )
        log_scroll.grid(row=0, column=1, pady=8, sticky="ns")
        self.log_text.configure(yscrollcommand=log_scroll.set)

        # -- Log action buttons --
        log_btns = ctk.CTkFrame(right_frame, fg_color="transparent")
        log_btns.grid(row=2, column=0, padx=16, pady=8, sticky="ew")
        log_btns.grid_columnconfigure((0, 1), weight=1)

        self.btn_save_log = ctk.CTkButton(log_btns, text="Save Output (.md)", command=self._save_log)
        self.btn_save_log.grid(row=0, column=0, padx=4, sticky="e")

        self.btn_clear_log = ctk.CTkButton(log_btns, text="Clear Log", command=self._clear_log)
        self.btn_clear_log.grid(row=0, column=1, padx=4, sticky="w")

        # -- Separator --
        sep3 = ctk.CTkFrame(right_frame, height=2, fg_color=("gray75", "gray30"))
        sep3.grid(row=3, column=0, padx=16, pady=12, sticky="ew")

        # -- Supported formats chips --
        chips_label = ctk.CTkLabel(right_frame, text="Supported Formats", font=ctk.CTkFont(size=14, weight="bold"))
        chips_label.grid(row=4, column=0, padx=16, pady=(0, 6), sticky="w")

        chips_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        chips_frame.grid(row=5, column=0, padx=16, pady=(0, 16), sticky="ew")

        self._build_chips(chips_frame)

    # -----------------------------------------------------------------------
    # Chip builder
    # -----------------------------------------------------------------------

    def _build_chips(self, parent):
        groups = [
            ("Office", [".docx", ".pptx", ".xlsx", ".xls", ".msg"]),
            ("Documents", [".pdf", ".epub", ".ipynb", ".txt", ".md", ".zip"]),
            ("Images", [".jpg", ".jpeg", ".png"]),
            ("Audio/Video", [".wav", ".mp3", ".m4a", ".mp4"]),
            ("Web & Data", [".html", ".htm", ".csv", ".json", ".jsonl", ".xml", ".rss", ".atom"]),
        ]

        col = 0
        for group_name, exts in groups:
            label = ctk.CTkLabel(
                parent,
                text=f"{group_name}:  {'  '.join(exts)}",
                font=ctk.CTkFont(size=10),
                fg_color=("gray85", "gray25"),
                corner_radius=6,
                padx=8,
                pady=4,
            )
            label.grid(row=0, column=col, padx=4, pady=2, sticky="w")
            col += 1

    # -----------------------------------------------------------------------
    # Queue actions
    # -----------------------------------------------------------------------

    def _add_files(self):
        paths = filedialog.askopenfilenames(
            title="Select Files to Convert",
            filetypes=FILE_FILTERS,
        )
        if not paths:
            return
        for p in paths:
            if p not in self.file_queue:
                ext = Path(p).suffix.lower()
                if ext in SUPPORTED_EXTENSIONS:
                    self.file_queue.append(p)
                else:
                    self._log_append(f"[SKIP] Unsupported format: {Path(p).name}\n")
        self._refresh_listbox()
        self._update_status(f"{len(self.file_queue)} file(s) in queue")

    def _remove_selected(self):
        indices = list(self.listbox.curselection())
        if not indices:
            return
        for i in reversed(indices):
            self.file_queue.pop(i)
        self._refresh_listbox()
        self._update_status(f"{len(self.file_queue)} file(s) in queue")

    def _clear_all(self):
        self.file_queue.clear()
        self._refresh_listbox()
        self._update_status("Queue cleared")

    def _refresh_listbox(self):
        self.listbox.delete(0, tk.END)
        for p in self.file_queue:
            self.listbox.insert(tk.END, Path(p).name)

    # -----------------------------------------------------------------------
    # Options actions
    # -----------------------------------------------------------------------

    def _browse_output(self):
        d = filedialog.askdirectory(title="Select Output Folder")
        if d:
            self.output_var.set(d)

    # -----------------------------------------------------------------------
    # Conversion
    # -----------------------------------------------------------------------

    def _start_conversion(self):
        if not _check_markitdown():
            return
        if not self.file_queue:
            messagebox.showwarning("Empty Queue", "Add files to the queue first.")
            return
        if self._converting:
            return

        self._converting = True
        self.btn_convert.configure(state="disabled", text="Converting...")
        self.progress.set(0)
        self.conversion_log.clear()
        self._clear_log()

        output_dir = self.output_var.get()
        if not output_dir or output_dir == "(same as source)":
            output_dir = None  # signal to use source dir

        overwrite = self.overwrite_var.get()
        open_folder = self.open_folder_var.get()

        t = threading.Thread(
            target=self._worker,
            args=(list(self.file_queue), output_dir, overwrite, open_folder),
            daemon=True,
        )
        t.start()

    def _worker(self, files, output_dir, overwrite, open_folder):
        total = len(files)
        for idx, fp in enumerate(files):
            src_dir = str(Path(fp).parent)
            out_dir = output_dir if output_dir else src_dir

            out_path, error = _convert_single(fp, out_dir, overwrite)

            preview = ""
            if not error:
                try:
                    preview = Path(out_path).read_text(encoding="utf-8")[:PREVIEW_LIMIT]
                except Exception:
                    pass

            entry = {
                "file": Path(fp).name,
                "status": "ok" if not error else "err",
                "preview": preview,
                "output": out_path,
                "error": error,
            }
            self.conversion_log.append(entry)

            # Update UI from main thread
            self.after(0, self._log_entry, entry)
            self.after(0, self.progress.set, (idx + 1) / total)
            self.after(0, self._update_status, f"Converting {idx + 1}/{total} — {Path(fp).name}")

        # Done
        self.after(0, self._conversion_done, open_folder, out_dir if output_dir else src_dir)

    def _conversion_done(self, open_folder, last_dir):
        self._converting = False
        self.btn_convert.configure(state="normal", text="Convert All")
        ok = sum(1 for e in self.conversion_log if e["status"] == "ok")
        err = sum(1 for e in self.conversion_log if e["status"] == "err")
        self._update_status(f"Done — {ok} succeeded, {err} failed")
        if open_folder:
            try:
                os.startfile(last_dir)
            except Exception:
                pass

    # -----------------------------------------------------------------------
    # Log helpers
    # -----------------------------------------------------------------------

    def _log_append(self, text: str):
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, text)
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _log_entry(self, entry: dict):
        icon = "\u2713" if entry["status"] == "ok" else "\u2717"
        self._log_append(f"\n{icon} {entry['file']}\n")
        if entry["error"]:
            self._log_append(f"   Error: {entry['error']}\n")
        else:
            self._log_append(f"   Output: {entry['output']}\n")
            if entry["preview"]:
                self._log_append(f"   Preview: {entry['preview'][:200]}...\n")
        self._log_append("-" * 60 + "\n")

    def _clear_log(self):
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _update_status(self, text: str):
        self.status_label.configure(text=text)

    # -----------------------------------------------------------------------
    # Save log
    # -----------------------------------------------------------------------

    def _save_log(self):
        if not self.conversion_log:
            messagebox.showinfo("No Log", "Nothing to save yet.")
            return

        path = filedialog.asksaveasfilename(
            title="Save Conversion Log",
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("All Files", "*.*")],
            initialfile=f"markitdown_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
        )
        if not path:
            return

        lines = [f"# MarkItDown Conversion Log\n", f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"]
        for e in self.conversion_log:
            icon = "\u2713" if e["status"] == "ok" else "\u2717"
            lines.append(f"## {icon} {e['file']}\n")
            if e["error"]:
                lines.append(f"**Error:** {e['error']}\n")
            else:
                lines.append(f"**Output:** `{e['output']}`\n\n")
                lines.append("```markdown\n")
                lines.append(e["preview"] + ("\n...\n" if len(e["preview"]) >= PREVIEW_LIMIT else "\n"))
                lines.append("```\n")
            lines.append("\n---\n\n")

        Path(path).write_text("".join(lines), encoding="utf-8")
        messagebox.showinfo("Saved", f"Log saved to:\n{path}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    app = MarkItDownApp()
    app.mainloop()


if __name__ == "__main__":
    main()
