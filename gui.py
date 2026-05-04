import tkinter as tk
from tkinter import ttk, scrolledtext
from lexer import Lexer
from semantic_analyzer import SemanticAnalyzer


class ModernGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Compiler - Phase 1 & 2")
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
        }

        self._last_tokens = []
        self.setup_ui()

    # ------------------------------------------------------------------ UI

    def setup_ui(self):
        # ---- header ----
        header = tk.Frame(self.root, bg=self.colors['secondary_bg'], height=60)
        header.pack(fill='x', padx=10, pady=(10, 0))
        header.pack_propagate(False)

        tk.Label(header, text="Compiler",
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
            btn_frame, text="Scan  (Phase 1)",
            command=self._scan_code,
            bg=self.colors['success'], fg='white',
            font=('Segoe UI', 11, 'bold'),
            relief='flat', padx=16, pady=8, cursor='hand2')
        self.scan_btn.pack(side='left', padx=5)

        self.analyze_btn = tk.Button(
            btn_frame, text="Analyze  (Phase 2)",
            command=self._analyze_code,
            bg=self.colors['accent'], fg='white',
            font=('Segoe UI', 11, 'bold'),
            relief='flat', padx=16, pady=8, cursor='hand2')
        self.analyze_btn.pack(side='left', padx=5)

        self.clear_btn = tk.Button(
            btn_frame, text="Clear",
            command=self._clear_all,
            bg=self.colors['error'], fg='white',
            font=('Segoe UI', 11, 'bold'),
            relief='flat', padx=16, pady=8, cursor='hand2')
        self.clear_btn.pack(side='left', padx=5)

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
        style.configure('modern.Horizontal.TProgressbar',
                        background=self.colors['accent'],
                        troughcolor=self.colors['secondary_bg'],
                        borderwidth=0, thickness=4)

        self.notebook = ttk.Notebook(right_panel, style='Dark.TNotebook')
        self.notebook.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        # Tab 1 — Lexer output
        tab1 = tk.Frame(self.notebook, bg=self.colors['secondary_bg'])
        self.notebook.add(tab1, text='Phase 1 — Tokens')

        self.tokens_output = scrolledtext.ScrolledText(
            tab1, wrap=tk.WORD,
            bg='#1c2128', fg=self.colors['text'],
            font=('Consolas', 10), relief='flat',
            padx=10, pady=10, state='disabled')
        self.tokens_output.pack(fill='both', expand=True)

        self._configure_tags(self.tokens_output)

        # Tab 2 — Semantic analysis output
        tab2 = tk.Frame(self.notebook, bg=self.colors['secondary_bg'])
        self.notebook.add(tab2, text='Phase 2 — Semantic')

        # Symbol table (top half)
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

        # Errors / warnings (bottom half)
        tk.Label(tab2, text="Errors & Warnings",
                 font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['secondary_bg'],
                 fg=self.colors['text']).pack(anchor='w', padx=10, pady=(4, 2))

        self.semantic_output = scrolledtext.ScrolledText(
            tab2, wrap=tk.WORD,
            bg='#1c2128', fg=self.colors['text'],
            font=('Consolas', 10), relief='flat',
            padx=10, pady=10, state='disabled', height=10)
        self.semantic_output.pack(fill='both', expand=True, padx=10, pady=(0, 8))

        self._configure_tags(self.semantic_output)

        # Status bar + progress
        self.progress = ttk.Progressbar(self.root, mode='indeterminate',
                                        style='modern.Horizontal.TProgressbar')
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
        if not code:
            self._write_output(self.tokens_output,
                               "Please enter some code first.\n", 'error')
            return
        self.progress.start(10)
        self.status_var.set("Scanning…")
        self.scan_btn.config(state='disabled')
        self.root.after(400, lambda: self._do_scan(code))

    def _do_scan(self, code):
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self._last_tokens = tokens

        out = self.tokens_output
        out.config(state='normal')
        out.delete('1.0', tk.END)

        out.insert(tk.END, "=== TOKENS ===\n\n", 'header')
        for tok in tokens:
            if tok.type == 'EOF':
                break
            out.insert(tk.END, f"{tok.type:20} ", 'type')
            out.insert(tk.END, f"| {tok.value:15} ", 'value')
            out.insert(tk.END, f"| Line {tok.line}, Col {tok.column}\n", 'meta')

        if errors:
            out.insert(tk.END, "\n=== LEXER ERRORS ===\n\n", 'error_header')
            for e in errors:
                out.insert(tk.END, f"  {e}\n", 'error')

        out.config(state='disabled')
        self.progress.stop()
        self.status_var.set(
            f"Phase 1 done — {len(tokens) - 1} token(s)"
            + (f", {len(errors)} error(s)" if errors else ""))
        self.scan_btn.config(state='normal')
        self.notebook.select(0)

        self.root.after(150, lambda: self.scan_btn.config(
            bg='#2ea043',
            **{}
        ))
        self.root.after(350, lambda: self.scan_btn.config(
            bg=self.colors['success']))

    def _analyze_code(self):
        code = self.code_input.get('1.0', tk.END).strip()
        if not code:
            self._write_output(self.semantic_output,
                               "Please enter some code first.\n", 'error')
            return
        self.progress.start(10)
        self.status_var.set("Running semantic analysis…")
        self.analyze_btn.config(state='disabled')
        self.root.after(400, lambda: self._do_analyze(code))

    def _do_analyze(self, code):
        # Re-lex to get fresh tokens
        lexer = Lexer(code)
        tokens, lex_errors = lexer.tokenize()

        analyzer = SemanticAnalyzer(tokens)
        symbol_table, errors, warnings = analyzer.analyze()

        # ---- populate symbol table ----
        for row in self.sym_tree.get_children():
            self.sym_tree.delete(row)

        for name, info in symbol_table.items():
            init_str = "Yes" if info['initialized'] else "No"
            self.sym_tree.insert('', tk.END,
                                 values=(name, info['type'],
                                         info['line'], info['column'],
                                         init_str))

        # ---- populate error/warning panel ----
        out = self.semantic_output
        out.config(state='normal')
        out.delete('1.0', tk.END)

        if lex_errors:
            out.insert(tk.END, "=== LEXER ERRORS ===\n", 'error_header')
            for e in lex_errors:
                out.insert(tk.END, f"  {e}\n", 'error')
            out.insert(tk.END, "\n")

        if errors:
            out.insert(tk.END, "=== SEMANTIC ERRORS ===\n", 'error_header')
            for e in errors:
                out.insert(tk.END, f"  {e}\n", 'error')
            out.insert(tk.END, "\n")

        if warnings:
            out.insert(tk.END, "=== WARNINGS ===\n", 'header')
            for w in warnings:
                out.insert(tk.END, f"  {w}\n", 'warning')
            out.insert(tk.END, "\n")

        if not errors and not warnings and not lex_errors:
            out.insert(tk.END, "No errors found — semantics are valid.\n", 'ok')

        out.config(state='disabled')
        self.progress.stop()
        total_err = len(errors) + len(lex_errors)
        self.status_var.set(
            f"Phase 2 done — {len(symbol_table)} symbol(s), "
            f"{total_err} error(s), {len(warnings)} warning(s)"
        )
        self.analyze_btn.config(state='normal')
        self.notebook.select(1)

    def _clear_all(self):
        self.code_input.delete('1.0', tk.END)
        self.tokens_output.config(state='normal')
        self.tokens_output.delete('1.0', tk.END)
        self.tokens_output.config(state='disabled')
        self.semantic_output.config(state='normal')
        self.semantic_output.delete('1.0', tk.END)
        self.semantic_output.config(state='disabled')
        for row in self.sym_tree.get_children():
            self.sym_tree.delete(row)
        self.status_var.set("Cleared")

    # ------------------------------------------------------------------ utility

    def _write_output(self, widget, text, tag=''):
        widget.config(state='normal')
        widget.delete('1.0', tk.END)
        widget.insert(tk.END, text, tag)
        widget.config(state='disabled')


if __name__ == "__main__":
    root = tk.Tk()
    app = ModernGUI(root)
    root.mainloop()
