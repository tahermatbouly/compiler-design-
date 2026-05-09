import tkinter as tk
from tkinter import ttk, scrolledtext
from lexer import Lexer
from semantic_analyzer import SemanticAnalyzer
from interpreter import Interpreter


class ModernGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Compiler - Phase 1, 2 & 3")
        self.root.geometry("1300x750")
        self.root.configure(bg='#0d1117')

        self.colors = {
            'bg': '#0d1117',
            'secondary_bg': '#161b22',
            'border': '#30363d',
            'text': '#c9d1d9',
            'accent': '#58a6ff',
            'success': '#3fb950',
            'error': '#f85149',
            'warning': '#e3b341',
            'keyword': '#ff7b72',
            'operator': '#d2a8ff',
            'number': '#79c0ff',
            'string': '#a5d6ff',
            'table_header': '#21262d',
            'memory': '#7ee787'
        }

        self._last_tokens = []
        self.setup_ui()

    # ------------------------------------------------------------------ UI

    def setup_ui(self):
        # ... (rest of setup_ui header and left panel remains similar, just need to update buttons)
        header = tk.Frame(self.root, bg=self.colors['secondary_bg'], height=60)
        header.pack(fill='x', padx=10, pady=(10, 0))
        header.pack_propagate(False)

        tk.Label(header, text="Compiler Design Project - Phase 3",
                 font=('Segoe UI', 20, 'bold'),
                 bg=self.colors['secondary_bg'],
                 fg=self.colors['accent']).pack(side='left', padx=20, pady=15)

        # ---- main area ----
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Left panel — source code input
        left_panel = tk.Frame(main_frame, bg=self.colors['secondary_bg'],
                              relief='solid', borderwidth=1)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 5))

        tk.Label(left_panel, text="Source Code",
                 font=('Segoe UI', 12, 'bold'),
                 bg=self.colors['secondary_bg'],
                 fg=self.colors['text']).pack(pady=10, padx=10, anchor='w')

        self.code_input = scrolledtext.ScrolledText(
            left_panel, wrap=tk.WORD,
            bg='#1c2128', fg=self.colors['text'],
            font=('Consolas', 11),
            insertbackground=self.colors['text'],
            relief='flat', padx=10, pady=10)
        self.code_input.pack(fill='both', expand=True, padx=10, pady=10)
        self.code_input.bind('<KeyRelease>', self._on_code_change)

        # Right panel — tabbed output
        right_panel = tk.Frame(main_frame, bg=self.colors['secondary_bg'],
                               relief='solid', borderwidth=1)
        right_panel.pack(side='right', fill='both', expand=True, padx=(5, 0))

        # Buttons
        btn_frame = tk.Frame(right_panel, bg=self.colors['secondary_bg'])
        btn_frame.pack(fill='x', padx=10, pady=10)

        self.scan_btn = tk.Button(
            btn_frame, text="Scan",
            command=self._scan_code,
            bg=self.colors['success'], fg='white',
            font=('Segoe UI', 10, 'bold'),
            relief='flat', padx=12, pady=6, cursor='hand2')
        self.scan_btn.pack(side='left', padx=3)

        self.analyze_btn = tk.Button(
            btn_frame, text="Analyze",
            command=self._analyze_code,
            bg=self.colors['accent'], fg='white',
            font=('Segoe UI', 10, 'bold'),
            relief='flat', padx=12, pady=6, cursor='hand2')
        self.analyze_btn.pack(side='left', padx=3)

        self.execute_btn = tk.Button(
            btn_frame, text="Execute (P3)",
            command=self._execute_code,
            bg=self.colors['operator'], fg='black',
            font=('Segoe UI', 10, 'bold'),
            relief='flat', padx=12, pady=6, cursor='hand2')
        self.execute_btn.pack(side='left', padx=3)

        self.clear_btn = tk.Button(
            btn_frame, text="Clear",
            command=self._clear_all,
            bg=self.colors['error'], fg='white',
            font=('Segoe UI', 10, 'bold'),
            relief='flat', padx=12, pady=6, cursor='hand2')
        self.clear_btn.pack(side='left', padx=3)

        # Notebook
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Dark.TNotebook',
                        background=self.colors['secondary_bg'],
                        borderwidth=0)
        style.configure('Dark.TNotebook.Tab',
                        background=self.colors['table_header'],
                        foreground=self.colors['text'],
                        padding=[12, 6],
                        font=('Segoe UI', 10, 'bold'))
        style.map('Dark.TNotebook.Tab',
                  background=[('selected', self.colors['accent'])],
                  foreground=[('selected', 'white')])

        self.notebook = ttk.Notebook(right_panel, style='Dark.TNotebook')
        self.notebook.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        # Tab 1 — Lexer output
        tab1 = tk.Frame(self.notebook, bg=self.colors['secondary_bg'])
        self.notebook.add(tab1, text='Tokens')

        self.tokens_output = scrolledtext.ScrolledText(
            tab1, wrap=tk.WORD,
            bg='#1c2128', fg=self.colors['text'],
            font=('Consolas', 10), relief='flat',
            padx=10, pady=10, state='disabled')
        self.tokens_output.pack(fill='both', expand=True)

        self._configure_tags(self.tokens_output)

        # Tab 2 — Semantic analysis output
        tab2 = tk.Frame(self.notebook, bg=self.colors['secondary_bg'])
        self.notebook.add(tab2, text='Semantic')

        tk.Label(tab2, text="Symbol Table",
                 font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['secondary_bg'],
                 fg=self.colors['text']).pack(anchor='w', padx=10, pady=(8, 2))

        tree_frame = tk.Frame(tab2, bg=self.colors['secondary_bg'])
        tree_frame.pack(fill='both', expand=True, padx=10, pady=(0, 4))

        cols = ('Variable', 'Type', 'Line', 'Col', 'Initialized')
        style.configure('Dark.Treeview',
                        background='#1c2128',
                        foreground=self.colors['text'],
                        fieldbackground='#1c2128',
                        rowheight=24,
                        font=('Consolas', 10))
        style.configure('Dark.Treeview.Heading',
                        background=self.colors['table_header'],
                        foreground=self.colors['accent'],
                        font=('Segoe UI', 10, 'bold'))
        style.map('Dark.Treeview', background=[('selected', '#2d333b')])

        self.sym_tree = ttk.Treeview(tree_frame, columns=cols,
                                     show='headings', style='Dark.Treeview',
                                     height=6)
        for col in cols:
            self.sym_tree.heading(col, text=col)
            self.sym_tree.column(col, width=100, anchor='center')
        self.sym_tree.column('Variable', width=140)

        vsb = ttk.Scrollbar(tree_frame, orient='vertical',
                            command=self.sym_tree.yview)
        self.sym_tree.configure(yscrollcommand=vsb.set)
        self.sym_tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        self.semantic_output = scrolledtext.ScrolledText(
            tab2, wrap=tk.WORD,
            bg='#1c2128', fg=self.colors['text'],
            font=('Consolas', 10), relief='flat',
            padx=10, pady=10, state='disabled', height=8)
        self.semantic_output.pack(fill='both', expand=True, padx=10, pady=(0, 8))
        self._configure_tags(self.semantic_output)

        # Tab 3 — Memory output
        tab3 = tk.Frame(self.notebook, bg=self.colors['secondary_bg'])
        self.notebook.add(tab3, text='Memory (Phase 3)')

        tk.Label(tab3, text="Memory Update Log (Dynamic)",
                 font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['secondary_bg'],
                 fg=self.colors['text']).pack(anchor='w', padx=10, pady=(8, 2))

        mem_frame = tk.Frame(tab3, bg=self.colors['secondary_bg'])
        mem_frame.pack(fill='both', expand=True, padx=10, pady=(0, 4))

        mcols = ('Step', 'Variable', 'Value', 'Line')
        self.mem_tree = ttk.Treeview(mem_frame, columns=mcols,
                                     show='headings', style='Dark.Treeview',
                                     height=10)
        for col in mcols:
            self.mem_tree.heading(col, text=col)
            self.mem_tree.column(col, width=100, anchor='center')
        
        mvsb = ttk.Scrollbar(mem_frame, orient='vertical', command=self.mem_tree.yview)
        self.mem_tree.configure(yscrollcommand=mvsb.set)
        self.mem_tree.pack(side='left', fill='both', expand=True)
        mvsb.pack(side='right', fill='y')

        self.memory_summary = scrolledtext.ScrolledText(
            tab3, wrap=tk.WORD,
            bg='#1c2128', fg=self.colors['memory'],
            font=('Consolas', 11, 'bold'), relief='flat',
            padx=10, pady=10, state='disabled', height=5)
        self.memory_summary.pack(fill='both', expand=True, padx=10, pady=(0, 8))

        # Status bar + progress
        self.progress = ttk.Progressbar(self.root, mode='indeterminate')
        self.progress.pack(fill='x', padx=10, pady=(0, 2))

        self.status_var = tk.StringVar(value="Ready")
        tk.Label(self.root, textvariable=self.status_var,
                 bg=self.colors['secondary_bg'], fg=self.colors['text'],
                 font=('Segoe UI', 9), relief='flat',
                 anchor='w', padx=20, pady=4).pack(fill='x', side='bottom')

    def _configure_tags(self, widget):
        widget.tag_configure('header',
                             font=('Consolas', 11, 'bold'),
                             foreground=self.colors['accent'])
        widget.tag_configure('type',   foreground=self.colors['keyword'])
        widget.tag_configure('value',  foreground=self.colors['string'])
        widget.tag_configure('meta',   foreground='#8b949e')
        widget.tag_configure('error_header',
                             font=('Consolas', 11, 'bold'),
                             foreground=self.colors['error'])
        widget.tag_configure('error',  foreground=self.colors['error'])
        widget.tag_configure('warning', foreground=self.colors['warning'])
        widget.tag_configure('ok',     foreground=self.colors['success'])

    # ------------------------------------------------------------------ actions

    def _on_code_change(self, _event):
        self.status_var.set("Editing…")
        self.root.after(800, lambda: self.status_var.set("Ready"))

    def _scan_code(self):
        code = self.code_input.get('1.0', tk.END).strip()
        if not code: return
        self.progress.start(10)
        self._do_scan(code)

    def _do_scan(self, code):
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self._last_tokens = tokens
        out = self.tokens_output
        out.config(state='normal')
        out.delete('1.0', tk.END)
        out.insert(tk.END, "=== TOKENS ===\n\n", 'header')
        for tok in tokens:
            if tok.type == 'EOF': break
            out.insert(tk.END, f"{tok.type:20} ", 'type')
            out.insert(tk.END, f"| {tok.value:15} ", 'value')
            out.insert(tk.END, f"| Line {tok.line}, Col {tok.column}\n", 'meta')
        out.config(state='disabled')
        self.progress.stop()
        self.notebook.select(0)

    def _analyze_code(self):
        code = self.code_input.get('1.0', tk.END).strip()
        if not code: return
        self.progress.start(10)
        self._do_analyze(code)

    def _do_analyze(self, code):
        lexer = Lexer(code)
        tokens, _ = lexer.tokenize()
        analyzer = SemanticAnalyzer(tokens)
        symbol_table, errors, warnings = analyzer.analyze()
        for row in self.sym_tree.get_children(): self.sym_tree.delete(row)
        for name, info in symbol_table.items():
            init_str = "Yes" if info['initialized'] else "No"
            self.sym_tree.insert('', tk.END, values=(name, info['type'], info['line'], info['column'], init_str))
        
        out = self.semantic_output
        out.config(state='normal')
        out.delete('1.0', tk.END)
        if errors:
            out.insert(tk.END, "=== SEMANTIC ERRORS ===\n", 'error_header')
            for e in errors: out.insert(tk.END, f"  {e}\n", 'error')
        else:
            out.insert(tk.END, "No semantic errors found.\n", 'ok')
        out.config(state='disabled')
        self.progress.stop()
        self.notebook.select(1)
        return symbol_table

    def _execute_code(self):
        code = self.code_input.get('1.0', tk.END).strip()
        if not code: return
        self.progress.start(10)
        self.status_var.set("Executing Phase 3...")
        self.root.after(300, lambda: self._do_execute(code))

    def _do_execute(self, code):
        lexer = Lexer(code)
        tokens, _ = lexer.tokenize()
        
        analyzer = SemanticAnalyzer(tokens)
        symbol_table, errors, _ = analyzer.analyze()
        
        if errors:
            self.status_var.set("Cannot execute: Semantic errors found.")
            self.notebook.select(1)
            self.progress.stop()
            return

        interpreter = Interpreter(tokens, symbol_table)
        final_memory, history, runtime_errors = interpreter.execute()

        # Update Memory Table
        for row in self.mem_tree.get_children(): self.mem_tree.delete(row)
        for i, (var, val, line) in enumerate(history):
            self.mem_tree.insert('', tk.END, values=(i+1, var, val, f"Line {line}"))

        # Update Summary
        out = self.memory_summary
        out.config(state='normal')
        out.delete('1.0', tk.END)
        out.insert(tk.END, "=== FINAL MEMORY STATE ===\n", 'header')
        for var, val in final_memory.items():
            out.insert(tk.END, f"{var} = {val}\n")
        
        if runtime_errors:
            out.insert(tk.END, "\n=== RUNTIME ERRORS ===\n", 'error_header')
            for e in runtime_errors: out.insert(tk.END, f"  {e}\n", 'error')
            
        out.config(state='disabled')
        self.progress.stop()
        self.status_var.set("Phase 3 complete.")
        self.notebook.select(2)

    def _clear_all(self):
        self.code_input.delete('1.0', tk.END)
        self.tokens_output.config(state='normal'); self.tokens_output.delete('1.0', tk.END); self.tokens_output.config(state='disabled')
        self.semantic_output.config(state='normal'); self.semantic_output.delete('1.0', tk.END); self.semantic_output.config(state='disabled')
        self.memory_summary.config(state='normal'); self.memory_summary.delete('1.0', tk.END); self.memory_summary.config(state='disabled')
        for row in self.sym_tree.get_children(): self.sym_tree.delete(row)
        for row in self.mem_tree.get_children(): self.mem_tree.delete(row)
        self.status_var.set("Cleared")

    def _write_output(self, widget, text, tag=''):
        widget.config(state='normal'); widget.delete('1.0', tk.END); widget.insert(tk.END, text, tag); widget.config(state='disabled')


if __name__ == "__main__":
    root = tk.Tk()
    app = ModernGUI(root)
    root.mainloop()
