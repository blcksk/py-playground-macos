import inspect
import platform
import tkinter as tk
from tkinter import ttk, messagebox

from examples import EXAMPLES
from runner import call_user_function, run_code


class PyPlaygroundApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PyPlayground — Python Function & Basics Tester")
        self.geometry("1080x760")
        self.minsize(850, 600)

        self.current_functions = {}
        self.mono_font = ("Menlo", 13) if platform.system() == "Darwin" else ("Consolas", 11)

        self._build_ui()
        self._load_first_example()
        self._bind_shortcuts()

    def _build_ui(self):
        # Top toolbar
        toolbar = ttk.Frame(self, padding=(10, 8))
        toolbar.pack(fill=tk.X)

        ttk.Label(toolbar, text="PyPlayground", font=("Helvetica", 15, "bold")).pack(side=tk.LEFT)

        run_btn = ttk.Button(toolbar, text="▶ Run Code (⌘↩)", command=self.on_run_code)
        run_btn.pack(side=tk.RIGHT, padx=(6, 0))

        reset_btn = ttk.Button(toolbar, text="↺ Reset Example", command=self.on_reset_example)
        reset_btn.pack(side=tk.RIGHT)

        # Main split layout: Left (Lesson list) | Right (Editor + Output + Function Tester)
        main_pane = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Left sidebar: Examples
        sidebar = ttk.Frame(main_pane, width=230, padding=(0, 0, 8, 0))
        main_pane.add(sidebar, weight=0)

        ttk.Label(sidebar, text="Python Basics Lessons", font=("Helvetica", 12, "bold")).pack(
            anchor=tk.W, pady=(0, 6)
        )

        self.example_listbox = tk.Listbox(sidebar, activestyle="none", exportselection=False)
        self.example_listbox.pack(fill=tk.BOTH, expand=True)
        for title in EXAMPLES:
            self.example_listbox.insert(tk.END, title)
        self.example_listbox.bind("<<ListboxSelect>>", self.on_select_example)

        # Right side vertical pane
        right_pane = ttk.PanedWindow(main_pane, orient=tk.VERTICAL)
        main_pane.add(right_pane, weight=1)

        # 1. Description + Code Editor
        editor_container = ttk.Frame(right_pane)
        right_pane.add(editor_container, weight=3)

        self.desc_label = ttk.Label(
            editor_container,
            text="",
            wraplength=760,
            justify=tk.LEFT,
            padding=(4, 4),
        )
        self.desc_label.pack(fill=tk.X)

        editor_frame = ttk.Frame(editor_container)
        editor_frame.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        self.code_editor = tk.Text(
            editor_frame,
            font=self.mono_font,
            undo=True,
            wrap=tk.NONE,
            bg="#1E1E1E",
            fg="#D4D4D4",
            insertbackground="#FFFFFF",
            padx=10,
            pady=10,
        )
        code_scroll_y = ttk.Scrollbar(editor_frame, orient=tk.VERTICAL, command=self.code_editor.yview)
        self.code_editor.configure(yscrollcommand=code_scroll_y.set)
        self.code_editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        code_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # 2. Output Console
        output_container = ttk.LabelFrame(right_pane, text="Console Output", padding=6)
        right_pane.add(output_container, weight=2)

        self.output_text = tk.Text(
            output_container,
            font=self.mono_font,
            height=9,
            state=tk.DISABLED,
            bg="#141414",
            fg="#9CDCFE",
            padx=8,
            pady=6,
        )
        self.output_text.tag_configure("error", foreground="#F48771")
        self.output_text.tag_configure("meta", foreground="#6A9955")

        out_scroll_y = ttk.Scrollbar(output_container, orient=tk.VERTICAL, command=self.output_text.yview)
        self.output_text.configure(yscrollcommand=out_scroll_y.set)
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        out_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # 3. Interactive Function Tester
        tester_frame = ttk.LabelFrame(
            right_pane,
            text="Function Tester (Run code above first, then test any function individually)",
            padding=8,
        )
        right_pane.add(tester_frame, weight=1)

        controls = ttk.Frame(tester_frame)
        controls.pack(fill=tk.X)

        ttk.Label(controls, text="Function:").pack(side=tk.LEFT)
        self.func_var = tk.StringVar()
        self.func_combo = ttk.Combobox(controls, textvariable=self.func_var, state="readonly", width=22)
        self.func_combo.pack(side=tk.LEFT, padx=(6, 12))
        self.func_combo.bind("<<ComboboxSelected>>", self.on_func_selected)

        ttk.Label(controls, text="Arguments:").pack(side=tk.LEFT)
        self.args_entry = ttk.Entry(controls, font=self.mono_font)
        self.args_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 8))
        self.args_entry.bind("<Return>", lambda _e: self.on_test_function())

        ttk.Button(controls, text="Call Function", command=self.on_test_function).pack(side=tk.LEFT)

        self.sig_label = ttk.Label(tester_frame, text="Signature: (run code to detect functions)")
        self.sig_label.pack(anchor=tk.W, pady=(6, 4))

        self.tester_result = tk.Text(
            tester_frame,
            font=self.mono_font,
            height=4,
            state=tk.DISABLED,
            bg="#181818",
            fg="#CE9178",
            padx=8,
            pady=4,
        )
        self.tester_result.pack(fill=tk.BOTH, expand=True)

    def _bind_shortcuts(self):
        # macOS Command+Return and Ctrl+Return fallback
        self.bind("<Command-Return>", lambda _e: self.on_run_code())
        self.bind("<Control-Return>", lambda _e: self.on_run_code())
        # Make Tab insert 4 spaces instead of switching widget focus
        self.code_editor.bind("<Tab>", self._insert_spaces)

    @staticmethod
    def _insert_spaces(event):
        event.widget.insert(tk.INSERT, "    ")
        return "break"

    def _load_first_example(self):
        self.example_listbox.selection_set(0)
        self.on_select_example()

    def on_select_example(self, _event=None):
        selection = self.example_listbox.curselection()
        if not selection:
            return
        title = self.example_listbox.get(selection[0])
        lesson = EXAMPLES[title]
        self.desc_label.config(text=lesson["description"])
        self.code_editor.delete("1.0", tk.END)
        self.code_editor.insert("1.0", lesson["code"])
        self.on_run_code()

    def on_reset_example(self):
        if messagebox.askyesno("Reset Code", "Restore the original example code?"):
            self.on_select_example()

    def on_run_code(self):
        code = self.code_editor.get("1.0", tk.END)
        result = run_code(code)

        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)

        if result.stdout:
            self.output_text.insert(tk.END, result.stdout)
        if result.stderr:
            self.output_text.insert(tk.END, result.stderr, "error")
        if not result.stdout and not result.stderr:
            self.output_text.insert(tk.END, "(Code finished with no printed output.)\n", "meta")

        status = "Success" if result.success else "Error"
        self.output_text.insert(
            tk.END, f"\n--- {status} in {result.elapsed_ms:.2f} ms ---", "meta"
        )
        self.output_text.config(state=tk.DISABLED)

        # Populate Function Tester dropdown
        self.current_functions = result.functions
        func_names = list(self.current_functions.keys())
        self.func_combo["values"] = func_names
        if func_names:
            self.func_combo.current(0)
            self.on_func_selected()
        else:
            self.func_var.set("")
            self.sig_label.config(text="Signature: No user-defined functions found in code.")

    def on_func_selected(self, _event=None):
        name = self.func_var.get()
        fn = self.current_functions.get(name)
        if not fn:
            return
        sig = inspect.signature(fn)
        doc = (inspect.getdoc(fn) or "No docstring").splitlines()[0]
        self.sig_label.config(text=f"def {name}{sig}   —   {doc}")

    def on_test_function(self):
        name = self.func_var.get()
        fn = self.current_functions.get(name)
        if not fn:
            messagebox.showinfo("No Function", "Please run code containing a function first.")
            return

        args_text = self.args_entry.get().strip()
        ok, printed, return_text = call_user_function(fn, args_text)

        self.tester_result.config(state=tk.NORMAL)
        self.tester_result.delete("1.0", tk.END)
        if printed:
            self.tester_result.insert(tk.END, f"Printed:\n{printed}\n")
        label = "Returned" if ok else "Error"
        self.tester_result.insert(tk.END, f"{label}: {return_text}")
        self.tester_result.config(state=tk.DISABLED)


if __name__ == "__main__":
    app = PyPlaygroundApp()
    app.mainloop()
