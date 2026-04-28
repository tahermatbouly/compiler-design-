import tkinter as tk
from tkinter import ttk, scrolledtext
from lexer import Lexer
import json

class ModernGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Compiler Scanner - Phase 1")
        self.root.geometry("1200x700")
        self.root.configure(bg='#0d1117')
        
        # GitHub-like color scheme
        self.colors = {
            'bg': '#0d1117',
            'secondary_bg': '#161b22',
            'border': '#30363d',
            'text': '#c9d1d9',
            'accent': '#58a6ff',
            'success': '#3fb950',
            'error': '#f85149',
            'keyword': '#ff7b72',
            'operator': '#d2a8ff',
            'number': '#79c0ff',
            'string': '#a5d6ff'
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg=self.colors['secondary_bg'], height=60)
        header.pack(fill='x', padx=10, pady=10)
        header.pack_propagate(False)
        
        title = tk.Label(header, text="🔧 Compiler Scanner", 
                        font=('Segoe UI', 20, 'bold'),
                        bg=self.colors['secondary_bg'],
                        fg=self.colors['accent'])
        title.pack(side='left', padx=20, pady=15)
        
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left panel - Code Input
        left_panel = tk.Frame(main_frame, bg=self.colors['secondary_bg'],
                             relief='solid', borderwidth=1)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        tk.Label(left_panel, text="📝 Source Code", 
                font=('Segoe UI', 12, 'bold'),
                bg=self.colors['secondary_bg'],
                fg=self.colors['text']).pack(pady=10, padx=10, anchor='w')
        
        self.code_input = scrolledtext.ScrolledText(left_panel,
                                                   wrap=tk.WORD,
                                                   bg='#1c2128',
                                                   fg=self.colors['text'],
                                                   font=('Consolas', 11),
                                                   insertbackground=self.colors['text'],
                                                   relief='flat',
                                                   padx=10,
                                                   pady=10)
        self.code_input.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Bind Enter key for animation
        self.code_input.bind('<KeyRelease>', self.on_code_change)
        
        # Right panel
        right_panel = tk.Frame(main_frame, bg=self.colors['secondary_bg'],
                              relief='solid', borderwidth=1)
        right_panel.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        # Buttons frame
        btn_frame = tk.Frame(right_panel, bg=self.colors['secondary_bg'])
        btn_frame.pack(fill='x', padx=10, pady=10)
        
        self.scan_btn = tk.Button(btn_frame, text="🚀 Scan Code",
                                 command=self.scan_code,
                                 bg=self.colors['success'],
                                 fg='white',
                                 font=('Segoe UI', 11, 'bold'),
                                 relief='flat',
                                 padx=20,
                                 pady=8,
                                 cursor='hand2')
        self.scan_btn.pack(side='left', padx=5)
        
        self.clear_btn = tk.Button(btn_frame, text="🗑️ Clear",
                                  command=self.clear_all,
                                  bg=self.colors['error'],
                                  fg='white',
                                  font=('Segoe UI', 11, 'bold'),
                                  relief='flat',
                                  padx=20,
                                  pady=8,
                                  cursor='hand2')
        self.clear_btn.pack(side='left', padx=5)
        
        # Tokens frame
        tokens_frame = tk.Frame(right_panel, bg=self.colors['secondary_bg'])
        tokens_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        tk.Label(tokens_frame, text="📊 Tokens Output",
                font=('Segoe UI', 12, 'bold'),
                bg=self.colors['secondary_bg'],
                fg=self.colors['text']).pack(pady=10, anchor='w')
        
        self.tokens_output = scrolledtext.ScrolledText(tokens_frame,
                                                      wrap=tk.WORD,
                                                      bg='#1c2128',
                                                      fg=self.colors['text'],
                                                      font=('Consolas', 10),
                                                      relief='flat',
                                                      padx=10,
                                                      pady=10,
                                                      state='disabled')
        self.tokens_output.pack(fill='both', expand=True)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(self.root, textvariable=self.status_var,
                             bg=self.colors['secondary_bg'],
                             fg=self.colors['text'],
                             font=('Segoe UI', 9),
                             relief='flat',
                             anchor='w',
                             padx=20,
                             pady=5)
        status_bar.pack(fill='x', side='bottom')
        
        # Progress bar (hidden initially)
        self.progress = ttk.Progressbar(self.root, mode='indeterminate',
                                       style='modern.Horizontal.TProgressbar')
        self.progress.pack(fill='x', padx=10, pady=(0, 5))
    
    def on_code_change(self, event):
        # Live update animation
        self.status_var.set("Typing...")
        self.root.after(1000, lambda: self.status_var.set("Ready"))
    
    def scan_code(self):
        code = self.code_input.get('1.0', tk.END).strip()
        if not code:
            self.show_error("Please enter some code first!")
            return
        
        # Start animation
        self.progress.start(10)
        self.status_var.set("Scanning...")
        self.scan_btn.config(state='disabled')
        
        # Process after a delay for animation
        self.root.after(500, lambda: self.process_code(code))
    
    def process_code(self, code):
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        
        # Clear previous output
        self.tokens_output.config(state='normal')
        self.tokens_output.delete('1.0', tk.END)
        
        # Display tokens with colors
        self.tokens_output.insert(tk.END, "=== TOKENS ===\n\n", 'header')
        
        for token in tokens:
            if token.type == 'EOF':
                break
            
            self.tokens_output.insert(tk.END, f"{token.type:20} ", 'type')
            self.tokens_output.insert(tk.END, f"| {token.value:15} ", 'value')
            self.tokens_output.insert(tk.END, f"| Line: {token.line}, Col: {token.column}\n", 'meta')
        
        # Display errors if any
        if errors:
            self.tokens_output.insert(tk.END, "\n=== ERRORS ===\n\n", 'error_header')
            for error in errors:
                self.tokens_output.insert(tk.END, f"❌ {error}\n", 'error')
        
        self.tokens_output.config(state='disabled')
        
        # Stop animation
        self.progress.stop()
        self.status_var.set(f"Scan Complete! Found {len(tokens)-1} tokens")
        self.scan_btn.config(state='normal')
        
        # Success animation
        self.flash_success()
    
    def flash_success(self):
        original_bg = self.scan_btn.cget('bg')
        self.scan_btn.config(bg='#2ea043')
        self.root.after(200, lambda: self.scan_btn.config(bg=original_bg))
    
    def show_error(self, message):
        self.tokens_output.config(state='normal')
        self.tokens_output.delete('1.0', tk.END)
        self.tokens_output.insert(tk.END, f"❌ Error: {message}\n", 'error')
        self.tokens_output.config(state='disabled')
        self.status_var.set("Error occurred")
    
    def clear_all(self):
        self.code_input.delete('1.0', tk.END)
        self.tokens_output.config(state='normal')
        self.tokens_output.delete('1.0', tk.END)
        self.tokens_output.config(state='disabled')
        self.status_var.set("Cleared")

# Configure styles
def setup_styles():
    style = ttk.Style()
    style.theme_use('clam')
    style.configure('modern.Horizontal.TProgressbar',
                   background='#58a6ff',
                   troughcolor='#161b22',
                   borderwidth=0,
                   thickness=20)

if __name__ == "__main__":
    root = tk.Tk()
    setup_styles()
    app = ModernGUI(root)
    root.mainloop()