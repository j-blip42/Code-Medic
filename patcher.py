import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import re
import textwrap

class BatchPatcher(tk.Tk):
    # The command is defined FIRST so the button can find it
    def clear_all_cards(self):
        if messagebox.askyesno("Clear All", "Are you sure you want to clear all patch operations?"):
            for card in self.patch_cards:
                card["target"].delete("1.0", tk.END)
                card["code"].delete("1.0", tk.END)

    def __init__(self):
        super().__init__()
        self.title("Ketan's Code Medic")
        self.geometry("850x850")
        self.configure(bg="#f0f4f8")
        
        style = ttk.Style(self)
        if 'vista' in style.theme_names():
            style.theme_use('vista')
            
        # --- Top Section: File Selection ---
        top_frame = tk.Frame(self, bg="#f0f4f8", padx=20, pady=10)
        top_frame.pack(fill=tk.X)
        
        ttk.Label(top_frame, text="1. Target File", font=('Segoe UI', 12, 'bold'), background="#f0f4f8").pack(anchor="w")
        file_subframe = tk.Frame(top_frame, bg="#f0f4f8")
        file_subframe.pack(fill=tk.X, pady=5)
        self.file_entry = ttk.Entry(file_subframe, font=('Segoe UI', 10))
        self.file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=4)
        ttk.Button(file_subframe, text="Browse File", command=self.browse_file).pack(side=tk.RIGHT)

        # --- Global Defaults Section ---
        global_frame = tk.Frame(self, bg="#e2e8f0", padx=15, pady=10, relief="solid", bd=1)
        global_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        ttk.Label(global_frame, text="⚙️ Master Settings: ", font=('Segoe UI', 10, 'bold'), background="#e2e8f0").pack(side=tk.LEFT)
        
        self.global_mode_var = tk.StringVar(value="Replace Entire Function")
        self.global_mode_var.trace_add("write", self.sync_all_modes)
        
        modes = ["Generic Text Replace (Flexible)", "Replace Entire Function", "Insert After Function"]
        self.global_mode_dropdown = ttk.Combobox(global_frame, textvariable=self.global_mode_var, values=modes, state="readonly", width=28)
        self.global_mode_dropdown.pack(side=tk.LEFT, padx=10)
        
        self.global_align_var = tk.BooleanVar(value=True)
        self.global_align_var.trace_add("write", self.sync_all_alignments)
        
        tk.Checkbutton(global_frame, text="Auto-Align Checked", variable=self.global_align_var, bg="#e2e8f0", font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=10)
        
        # The perfectly wired Clear Button
        tk.Button(global_frame, text="🗑️ CLEAR ALL", command=self.clear_all_cards, bg="#fca5a5", fg="#991b1b", font=('Segoe UI', 8, 'bold'), relief="flat", padx=10).pack(side=tk.RIGHT)

        # --- Middle Section: Scrollable Patch Cards ---
        ttk.Label(self, text="2. Batch Operations", font=('Segoe UI', 12, 'bold'), background="#f0f4f8").pack(anchor="w", padx=20)
        
        canvas_frame = tk.Frame(self, bg="#f0f4f8", padx=20)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, bg="#ffffff", highlightthickness=1, highlightbackground="#cccccc")
        self.scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#ffffff", padx=15, pady=15)

        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=750)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.bind_all("<MouseWheel>", self._on_mousewheel)

        self.patch_cards = []
        
        for _ in range(3):
            self.add_patch_card()

        # --- Bottom Section: Action Buttons ---
        bottom_frame = tk.Frame(self, bg="#f0f4f8", padx=20, pady=15)
        bottom_frame.pack(fill=tk.X)
        
        tk.Button(bottom_frame, text="+ ADD ANOTHER PATCH", bg="#e0e0e0", fg="black", font=('Segoe UI', 10, 'bold'),
                  command=self.add_patch_card, height=2, width=25).pack(side=tk.LEFT)
                  
        tk.Button(bottom_frame, text="⚡ RUN ALL PATCHES", bg="#005A9E", fg="white", font=('Segoe UI', 12, 'bold'),
                  command=self.run_batch, height=2, width=30).pack(side=tk.RIGHT)

    def sync_all_modes(self, *args):
        new_mode = self.global_mode_var.get()
        for card in self.patch_cards:
            card["mode"].set(new_mode)

    def sync_all_alignments(self, *args):
        new_align = self.global_align_var.get()
        for card in self.patch_cards:
            card["auto_align"].set(new_align)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def browse_file(self):
        path = filedialog.askopenfilename()
        if path:
            self.file_entry.delete(0, tk.END)
            self.file_entry.insert(0, path)

    def add_patch_card(self):
        card_num = len(self.patch_cards) + 1
        card_frame = tk.Frame(self.scrollable_frame, bg="#ffffff", pady=10)
        card_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(card_frame, text=f"--- Patch Operation #{card_num} ---", font=('Segoe UI', 10, 'bold'), background="#ffffff", foreground="#005A9E").pack(anchor="w")
        
        mode_var = tk.StringVar(value=self.global_mode_var.get())
        modes = ["Generic Text Replace (Flexible)", "Replace Entire Function", "Insert After Function"]
        mode_dropdown = ttk.Combobox(card_frame, textvariable=mode_var, values=modes, state="readonly", width=32)
        mode_dropdown.pack(anchor="w", pady=(5, 10))

        ttk.Label(card_frame, text="Find/Target (Text or Function Name):", font=('Segoe UI', 9), background="#ffffff").pack(anchor="w")
        target_box = tk.Text(card_frame, height=2, font=('Consolas', 10), relief="solid", bd=1)
        target_box.pack(fill=tk.X, pady=(2, 10))

        code_lbl_frame = tk.Frame(card_frame, bg="#ffffff")
        code_lbl_frame.pack(fill=tk.X, anchor="w")
        
        ttk.Label(code_lbl_frame, text="Replace with / Insert this:", font=('Segoe UI', 9), background="#ffffff").pack(side=tk.LEFT)
        
        auto_align_var = tk.BooleanVar(value=self.global_align_var.get()) 
        tk.Checkbutton(code_lbl_frame, text="Auto-Align Indentation", variable=auto_align_var, bg="#ffffff", font=('Segoe UI', 8)).pack(side=tk.RIGHT)

        code_box = tk.Text(card_frame, height=5, font=('Consolas', 10), relief="solid", bd=1)
        code_box.pack(fill=tk.X)
        
        tk.Frame(card_frame, height=1, bg="#dddddd").pack(fill=tk.X, pady=(15, 0))

        self.patch_cards.append({
            "mode": mode_var,
            "target": target_box,
            "code": code_box,
            "auto_align": auto_align_var
        })

    def run_batch(self):
        file_path = self.file_entry.get().strip()
        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", "Please select a valid target file.")
            return

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        backup_path = file_path + ".bak"
        with open(backup_path, 'w', encoding='utf-8') as b:
            b.write(content)

        success_count = 0
        errors = []

        for i, card in enumerate(self.patch_cards):
            mode = card["mode"].get()
            target_text = card["target"].get("1.0", "end-1c").strip()
            new_code = card["code"].get("1.0", "end-1c")
            auto_align = card["auto_align"].get()

            if not target_text and not new_code.strip():
                continue

            if not target_text:
                errors.append(f"Patch #{i+1} skipped: No target provided.")
                continue

            if mode == "Generic Text Replace (Flexible)":
                words = target_text.split()
                if not words:
                    continue
                escaped_words = [re.escape(w) for w in words]
                flexible_pattern = r'\s+'.join(escaped_words)
                
                match = re.search(flexible_pattern, content)
                
                if match:
                    content = content[:match.start()] + new_code + content[match.end():]
                    success_count += 1
                else:
                    errors.append(f"Patch #{i+1} failed: Could not find matching text block.")

            else:
                pattern = rf"([ \t]*)(def\s+{re.escape(target_text)}\s*\(.*?\):)(.*?)((?=\n\S)|$)"
                match = re.search(pattern, content, re.DOTALL)

                if not match:
                    errors.append(f"Patch #{i+1} failed: Function '{target_text}' not found.")
                    continue

                if auto_align:
                    original_indent = match.group(1) 
                    clean_code = textwrap.dedent(new_code).strip() 
                    final_code = textwrap.indent(clean_code, original_indent)
                else:
                    final_code = new_code

                if mode == "Replace Entire Function":
                    content = content[:match.start()] + final_code + "\n" + content[match.end():]
                    success_count += 1
                else: 
                    end_of_function = match.end()
                    content = content[:end_of_function] + "\n\n" + final_code + content[end_of_function:]
                    success_count += 1

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        summary = f"Surgery Complete!\n\nSuccessfully applied {success_count} patches."
        if errors:
            summary += "\n\nWarnings/Errors:\n" + "\n".join(errors)
            
        if success_count > 0 or errors:
            messagebox.showinfo("Batch Report", summary)
        else:
            messagebox.showinfo("Notice", "No patches were filled out.")

if __name__ == "__main__":
    app = BatchPatcher()
    app.mainloop()
