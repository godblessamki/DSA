# gui.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
from datetime import datetime
import zipfile
import tempfile
from main import RSACipher


class DSAApp:
    """Aplikace pro elektronický podpis souborů (DSA projekt)"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("DSA - Elektronický podpis")
        self.root.geometry("1000x800")
        
        # Instance RSA
        self.rsa = RSACipher()
        
        # Proměnné
        self.selected_file = None
        self. selected_zip = None
        
        # Vytvoření GUI
        self.create_gui()
        
        # Úvodní log
        self.log("Aplikace DSA spuštěna")
        self.log("Připraveno k práci")
    
    def log(self, message, level="INFO"):
        """
        Přidá zprávu do logu aktivit
        level: INFO, SUCCESS, WARNING, ERROR
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Ikony podle typu
        icons = {
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "WARNING": "⚠️",
            "ERROR": "❌"
        }
        
        # Barvy podle typu
        colors = {
            "INFO": "#3498db",
            "SUCCESS":  "#27ae60",
            "WARNING": "#f39c12",
            "ERROR": "#e74c3c"
        }
        
        icon = icons.get(level, "•")
        color = colors.get(level, "black")
        
        log_entry = f"[{timestamp}] {icon} {message}\n"
        
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, log_entry)
        self.log_text.tag_add(level, f"end-{len(log_entry)+1}c", "end-1c")
        self.log_text.tag_config(level, foreground=color)
        self.log_text. see(tk.END)
        self.log_text.config(state='disabled')
        self.root.update()
    
    def create_gui(self):
        """Vytvoření grafického rozhraní"""
        
        # Hlavní kontejner - rozdělíme na levou a pravou část
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill='both', expand=True, padx=5, pady=5)
        
        # ========== LEVÁ STRANA - Ovládání ==========
        left_frame = ttk.Frame(main_container)
        main_container.add(left_frame, weight=3)
        
        # HLAVNÍ NADPIS
        header_frame = ttk.Frame(left_frame, padding="10")
        header_frame.pack(fill='x')
        
        ttk.Label(
            header_frame, 
            text="🔐 DSA - Elektronický podpis", 
            font=('Arial', 16, 'bold'),
            foreground='#2c3e50'
        ).pack()
        
        ttk.Label(
            header_frame,
            text="SHA3-512 (Keccak) + RSA",
            font=('Arial', 10),
            foreground='#7f8c8d'
        ).pack()
        
        # ========== SEKCE 1: GENEROVÁNÍ KLÍČŮ ==========
        keys_frame = ttk.LabelFrame(
            left_frame, 
            text="1️⃣ Generování klíčového páru", 
            padding="10"
        )
        keys_frame. pack(fill='x', padx=10, pady=5)
        
        keys_control = ttk.Frame(keys_frame)
        keys_control. pack(fill='x', pady=5)
        
        ttk.Label(
            keys_control, 
            text="Počet číslic (p, q):", 
            font=('Arial', 9)
        ).pack(side='left', padx=5)
        
        self.digit_spinbox = ttk.Spinbox(
            keys_control, 
            from_=60, 
            to=150, 
            width=6
        )
        self.digit_spinbox.set(80)
        self.digit_spinbox.pack(side='left', padx=5)
        
        ttk.Label(
            keys_control,
            text="(min.  60)",
            font=('Arial', 8),
            foreground='#95a5a6'
        ).pack(side='left')
        
        keys_buttons = ttk.Frame(keys_frame)
        keys_buttons.pack(fill='x', pady=5)
        
        ttk. Button(
            keys_buttons,
            text="🔑 Generovat klíče",
            command=self.generate_keys,
            width=20
        ).pack(side='left', padx=5)
        
        ttk.Button(
            keys_buttons,
            text="💾 Uložit klíče",
            command=self.save_keys,
            width=20
        ).pack(side='left', padx=5)
        
        self.keys_status = ttk.Label(
            keys_frame,
            text="⚪ Klíče nebyly vygenerovány",
            font=('Arial', 8),
            foreground='#95a5a6'
        )
        self.keys_status. pack(anchor='w', pady=3)
        
        # ========== SEKCE 2: VÝBĚR SOUBORU ==========
        file_frame = ttk. LabelFrame(
            left_frame,
            text="2️⃣ Výběr souboru k podepsání",
            padding="10"
        )
        file_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        ttk.Button(
            file_frame,
            text="📂 Vybrat soubor",
            command=self.select_file,
            width=20
        ).pack(pady=5)
        
        self.file_info_text = tk.Text(
            file_frame,
            height=8,
            font=('Courier', 8),
            wrap='none',
            state='disabled'
        )
        self.file_info_text.pack(fill='both', expand=True, pady=5)
        
        # ========== SEKCE 3: PODEPSÁNÍ ==========
        sign_frame = ttk.LabelFrame(
            left_frame,
            text="3️⃣ Podepsání souboru",
            padding="10"
        )
        sign_frame.pack(fill='x', padx=10, pady=5)
        
        # Řádek 1: Načtení klíče
        sign_row1 = ttk.Frame(sign_frame)
        sign_row1.pack(fill='x', pady=3)
        
        ttk. Button(
            sign_row1,
            text="📥 Načíst soukromý klíč",
            command=self.load_private_key,
            width=25
        ).pack(side='left', padx=5)
        
        self.private_key_status = ttk.Label(
            sign_row1,
            text="(nenahrán)",
            font=('Arial', 8),
            foreground='#95a5a6'
        )
        self.private_key_status.pack(side='left', padx=5)
        
        # Řádek 2: Podpis
        sign_row2 = ttk.Frame(sign_frame)
        sign_row2.pack(fill='x', pady=3)
        
        ttk.Button(
            sign_row2,
            text="✍️ Podepsat soubor",
            command=self. sign_file,
            width=25
        ).pack(side='left', padx=5)
        
        # ========== SEKCE 4: OVĚŘENÍ ==========
        verify_frame = ttk.LabelFrame(
            left_frame,
            text="4️⃣ Ověření podpisu",
            padding="10"
        )
        verify_frame.pack(fill='x', padx=10, pady=5)
        
        # Řádek 1: Výběr ZIP
        verify_row1 = ttk.Frame(verify_frame)
        verify_row1.pack(fill='x', pady=3)
        
        ttk.Button(
            verify_row1,
            text="📦 Vybrat ZIP s podpisem",
            command=self.select_zip_file,
            width=25
        ).pack(side='left', padx=5)
        
        self.zip_status = ttk.Label(
            verify_row1,
            text="(nevybrán)",
            font=('Arial', 8),
            foreground='#95a5a6'
        )
        self.zip_status.pack(side='left', padx=5)
        
        # Řádek 2: Načtení veřejného klíče
        verify_row2 = ttk.Frame(verify_frame)
        verify_row2.pack(fill='x', pady=3)
        
        ttk.Button(
            verify_row2,
            text="📥 Načíst veřejný klíč",
            command=self.load_public_key,
            width=25
        ).pack(side='left', padx=5)
        
        self. public_key_status = ttk.Label(
            verify_row2,
            text="(nenahrán)",
            font=('Arial', 8),
            foreground='#95a5a6'
        )
        self.public_key_status.pack(side='left', padx=5)
        
        # Řádek 3: Ověření
        verify_row3 = ttk.Frame(verify_frame)
        verify_row3.pack(fill='x', pady=3)
        
        ttk.Button(
            verify_row3,
            text="✅ Ověřit podpis",
            command=self. verify_signature,
            width=25
        ).pack(side='left', padx=5)
        
        # ========== PRAVÁ STRANA - Log a Stavy ==========
        right_frame = ttk.Frame(main_container)
        main_container. add(right_frame, weight=2)
        
        # LOG AKTIVIT
        log_frame = ttk.LabelFrame(
            right_frame,
            text="📋 Log aktivit",
            padding="10"
        )
        log_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=15,
            font=('Courier', 9),
            wrap='word',
            state='disabled',
            bg='#f8f9fa'
        )
        self.log_text.pack(fill='both', expand=True)
        
        # STAV PODPISU
        sign_status_frame = ttk. LabelFrame(
            right_frame,
            text="✍️ Stav podpisu",
            padding="10"
        )
        sign_status_frame.pack(fill='x', padx=5, pady=5)
        
        self.sign_status_text = tk.Text(
            sign_status_frame,
            height=4,
            font=('Arial', 9),
            wrap='word',
            state='disabled',
            bg='#ecf0f1',
            relief='flat'
        )
        self.sign_status_text. pack(fill='x')
        
        # Výchozí zpráva
        self.update_sign_status("Připraveno k podepsání", "INFO")
        
        # STAV OVĚŘENÍ
        verify_status_frame = ttk.LabelFrame(
            right_frame,
            text="✅ Stav ověření",
            padding="10"
        )
        verify_status_frame.pack(fill='x', padx=5, pady=5)
        
        self.verify_status_text = tk.Text(
            verify_status_frame,
            height=4,
            font=('Arial', 9),
            wrap='word',
            state='disabled',
            bg='#ecf0f1',
            relief='flat'
        )
        self.verify_status_text.pack(fill='x')
        
        # Výchozí zpráva
        self.update_verify_status("Připraveno k ověření", "INFO")
    
    def update_sign_status(self, message, status="INFO"):
        """Aktualizuje okno stavu podpisu"""
        colors = {
            "INFO": "#3498db",
            "SUCCESS": "#27ae60",
            "WARNING": "#f39c12",
            "ERROR": "#e74c3c"
        }
        
        self.sign_status_text.config(state='normal')
        self.sign_status_text.delete(1.0, tk.END)
        self.sign_status_text.insert(1.0, message)
        self.sign_status_text.tag_add("color", "1.0", "end")
        self.sign_status_text. tag_config("color", foreground=colors.get(status, "black"))
        self.sign_status_text.config(state='disabled')
    
    def update_verify_status(self, message, status="INFO"):
        """Aktualizuje okno stavu ověření"""
        colors = {
            "INFO": "#3498db",
            "SUCCESS": "#27ae60",
            "WARNING": "#f39c12",
            "ERROR": "#e74c3c"
        }
        
        self.verify_status_text.config(state='normal')
        self.verify_status_text.delete(1.0, tk.END)
        self.verify_status_text. insert(1.0, message)
        self.verify_status_text.tag_add("color", "1.0", "end")
        self.verify_status_text.tag_config("color", foreground=colors.get(status, "black"))
        self.verify_status_text.config(state='disabled')
    
    # ========== FUNKCE PRO KLÍČE ==========
    
    def generate_keys(self):
        """Generuje klíčový pár RSA"""
        try:
            digits = int(self.digit_spinbox. get())
            
            self.log(f"Zahájeno generování klíčů ({digits} číslic)", "INFO")
            
            if digits < 60:
                if not messagebox.askyesno(
                    "Varování",
                    f"Generujete klíče s {digits} číslicemi.\n\n"
                    f"Pro SHA3-512 podpis je potřeba minimálně 60 číslic.\n"
                    f"Doporučeno: 80-100 číslic.\n\n"
                    f"Pokračovat?",
                    icon='warning'
                ):
                    self.log("Generování klíčů zrušeno uživatelem", "WARNING")
                    return
            
            self.keys_status.config(
                text=f"⏳ Generuji...  (~ {digits//2}s)",
                foreground='#f39c12'
            )
            self.root.update()
            
            # Generování
            start_time = datetime.now()
            self.rsa. generate_keys(digits)
            duration = (datetime.now() - start_time).total_seconds()
            
            n_digits = len(str(self.rsa.public_key[0]))
            self.keys_status.config(
                text=f"✅ Vygenerovány (n:  {n_digits} číslic)",
                foreground='#27ae60'
            )
            
            self.log(f"Klíče úspěšně vygenerovány za {duration:.1f}s", "SUCCESS")
            self.log(f"Modul n má {n_digits} číslic", "INFO")
            
            messagebox.showinfo(
                "Úspěch",
                f"Klíčový pár byl vygenerován!\n\n"
                f"Prvočísla: {digits} číslic\n"
                f"Modul n: {n_digits} číslic\n"
                f"Čas:  {duration:.1f} sekund"
            )
            
        except Exception as e:
            self.keys_status.config(
                text="❌ Chyba při generování",
                foreground='#e74c3c'
            )
            self.log(f"CHYBA při generování klíčů: {str(e)}", "ERROR")
            messagebox.showerror("Chyba", f"Chyba při generování:\n\n{str(e)}")
    
    def save_keys(self):
        """Uloží oba klíče"""
        if not self.rsa.public_key or not self.rsa.private_key:
            messagebox.showwarning("Varování", "Nejprve vygenerujte klíče!")
            self.log("Pokus o uložení klíčů bez jejich vygenerování", "WARNING")
            return
        
        try:
            folder = filedialog.askdirectory(title="Vyberte složku pro uložení klíčů")
            
            if not folder:
                self.log("Uložení klíčů zrušeno", "INFO")
                return
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            public_filename = f"public_key_{timestamp}.pub"
            private_filename = f"private_key_{timestamp}.priv"
            
            public_path = os.path.join(folder, public_filename)
            private_path = os.path.join(folder, private_filename)
            
            with open(public_path, 'w') as f:
                f.write(self.rsa.export_public_key())
            
            with open(private_path, 'w') as f:
                f.write(self.rsa.export_private_key())
            
            self.log(f"Klíče uloženy:  {public_filename}, {private_filename}", "SUCCESS")
            
            messagebox.showinfo(
                "Úspěch",
                f"Klíče byly uloženy!\n\n"
                f"📁 {folder}\n\n"
                f"🔓 {public_filename}\n"
                f"🔒 {private_filename}"
            )
            
        except Exception as e:
            self.log(f"CHYBA při ukládání klíčů: {str(e)}", "ERROR")
            messagebox.showerror("Chyba", f"Chyba při ukládání:\n\n{str(e)}")
    
    def load_private_key(self):
        """Načte soukromý klíč"""
        file_path = filedialog.askopenfilename(
            title="Vyberte soukromý klíč",
            filetypes=[("Soukromý klíč", "*.priv"), ("Všechny soubory", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r') as f:
                key_string = f.read().strip()
            
            self.rsa.import_private_key(key_string)
            
            n_digits = len(str(self.rsa.private_key[0]))
            filename = os.path.basename(file_path)
            
            self.private_key_status.config(
                text=f"✓ {filename[: 20]}...",
                foreground='#27ae60'
            )
            
            self.log(f"Soukromý klíč načten: {filename} (n: {n_digits} číslic)", "SUCCESS")
            
            if n_digits < 60:
                self.log(f"VAROVÁNÍ: Klíč je malý ({n_digits} číslic)", "WARNING")
                messagebox.showwarning(
                    "Varování",
                    f"Klíč má jen {n_digits} číslic.\n"
                    f"Pro podpis je potřeba min. 60 číslic!"
                )
            else:
                messagebox.showinfo("Úspěch", f"Soukromý klíč načten!\n\nModul n: {n_digits} číslic")
            
        except Exception as e: 
            self.log(f"CHYBA při načítání soukromého klíče: {str(e)}", "ERROR")
            messagebox.showerror("Chyba", f"Chyba při načítání:\n\n{str(e)}")
    
    def load_public_key(self):
        """Načte veřejný klíč"""
        file_path = filedialog.askopenfilename(
            title="Vyberte veřejný klíč",
            filetypes=[("Veřejný klíč", "*.pub"), ("Všechny soubory", "*.*")]
        )
        
        if not file_path:
            return
        
        try: 
            with open(file_path, 'r') as f:
                key_string = f.read().strip()
            
            self.rsa.import_public_key(key_string)
            
            filename = os.path.basename(file_path)
            
            self.public_key_status.config(
                text=f"✓ {filename[:20]}.. .",
                foreground='#27ae60'
            )
            
            self.log(f"Veřejný klíč načten: {filename}", "SUCCESS")
            messagebox.showinfo("Úspěch", "Veřejný klíč byl načten!")
            
        except Exception as e:
            self. log(f"CHYBA při načítání veřejného klíče: {str(e)}", "ERROR")
            messagebox.showerror("Chyba", f"Chyba při načítání:\n\n{str(e)}")
    
    # ========== FUNKCE PRO SOUBORY ==========
    
    def select_file(self):
        """Vybere soubor k podepsání"""
        file_path = filedialog.askopenfilename(
            title="Vyberte soubor k podepsání",
            filetypes=[("Všechny soubory", "*.*")]
        )
        
        if not file_path:
            return
        
        self.selected_file = file_path
        self.display_file_info(file_path)
        
        filename = os.path.basename(file_path)
        self.log(f"Vybrán soubor: {filename}", "INFO")
    
    def display_file_info(self, file_path):
        """Zobrazí info o souboru"""
        try:
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            file_ext = os.path.splitext(file_path)[1]
            
            created = datetime.fromtimestamp(os. path.getctime(file_path))
            modified = datetime.fromtimestamp(os.path.getmtime(file_path))
            
            if file_size < 1024:
                size_str = f"{file_size} B"
            elif file_size < 1024 * 1024:
                size_str = f"{file_size / 1024:.2f} KB"
            elif file_size < 1024 * 1024 * 1024:
                size_str = f"{file_size / (1024 * 1024):.2f} MB"
            else: 
                size_str = f"{file_size / (1024 * 1024 * 1024):.2f} GB"
            
            info = "=" * 60 + "\n"
            info += "INFORMACE O SOUBORU\n"
            info += "=" * 60 + "\n\n"
            info += f"Název:       {file_name}\n"
            info += f"Cesta:      {file_path}\n"
            info += f"Typ:        {file_ext or '(bez přípony)'}\n"
            info += f"Velikost:    {size_str}\n"
            info += f"Vytvořen:   {created.strftime('%d.%m.%Y %H:%M:%S')}\n"
            info += f"Upraven:    {modified.strftime('%d.%m.%Y %H:%M:%S')}\n"
            info += "\n" + "=" * 60
            
            self.file_info_text.config(state='normal')
            self.file_info_text.delete(1.0, tk.END)
            self.file_info_text.insert(1.0, info)
            self.file_info_text.config(state='disabled')
            
        except Exception as e:
            self.log(f"CHYBA při čtení info o souboru: {str(e)}", "ERROR")
            messagebox.showerror("Chyba", f"Chyba při čtení:\n\n{str(e)}")
    
    def select_zip_file(self):
        """Vybere ZIP s podpisem"""
        zip_path = filedialog.askopenfilename(
            title="Vyberte ZIP s podepsaným souborem",
            filetypes=[("ZIP archiv", "*.zip"), ("Všechny soubory", "*.*")]
        )
        
        if not zip_path:
            return
        
        self.selected_zip = zip_path
        
        zip_name = os.path.basename(zip_path)
        self.zip_status.config(
            text=f"✓ {zip_name[:25]}...",
            foreground='#27ae60'
        )
        
        self.log(f"Vybrán ZIP: {zip_name}", "INFO")
    
    # ========== FUNKCE PRO PODPIS ==========
    
    def sign_file(self):
        """Podepíše soubor"""
        if not self.selected_file:
            messagebox. showwarning("Varování", "Nejprve vyberte soubor!")
            self.log("Pokus o podepsání bez výběru souboru", "WARNING")
            return
        
        if not self.rsa.private_key:
            messagebox. showwarning("Varování", "Nejprve načtěte soukromý klíč!")
            self.log("Pokus o podepsání bez načtení klíče", "WARNING")
            return
        
        n, d = self.rsa.private_key
        n_digits = len(str(n))
        
        if n_digits < 60:
            if not messagebox.askyesno(
                "Varování",
                f"Klíč má jen {n_digits} číslic.\n"
                f"Pro SHA3-512 je potřeba min. 60.\n\n"
                f"Pokračovat?",
                icon='warning'
            ):
                self.log("Podepsání zrušeno (malý klíč)", "WARNING")
                return
        
        try:
            self.update_sign_status("⏳ Podepisuji soubor.. .", "INFO")
            self.log("Zahájeno podepisování souboru", "INFO")
            
            signature = self.rsa.sign_file(self.selected_file)
            
            default_name = os.path.splitext(os.path.basename(self.selected_file))[0]
            save_path = filedialog.asksaveasfilename(
                title="Uložit podepsaný soubor",
                defaultextension=".zip",
                filetypes=[("ZIP archiv", "*.zip")],
                initialfile=f"{default_name}_signed.zip"
            )
            
            if not save_path:
                self.update_sign_status("Uložení zrušeno", "WARNING")
                self.log("Uložení podpisu zrušeno", "WARNING")
                return
            
            with zipfile.ZipFile(save_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(self.selected_file, os.path.basename(self.selected_file))
                sign_filename = f"{os.path.splitext(os. path.basename(self.selected_file))[0]}.sign"
                zipf.writestr(sign_filename, signature)
            
            save_name = os.path.basename(save_path)
            self.update_sign_status(f"✅ Úspěšně podepsáno!\n📦 {save_name}", "SUCCESS")
            self.log(f"Soubor podepsán: {save_name}", "SUCCESS")
            
            messagebox.showinfo(
                "Úspěch",
                f"Soubor byl podepsán!\n\n"
                f"📦 ZIP obsahuje:\n"
                f"  • Původní soubor\n"
                f"  • Elektronický podpis (. sign)\n\n"
                f"💾 {save_path}"
            )
            
        except Exception as e:
            self.update_sign_status(f"❌ CHYBA\n{str(e)[:50]}...", "ERROR")
            self.log(f"CHYBA při podepisování: {str(e)}", "ERROR")
            messagebox. showerror("Chyba", f"Chyba při podepisování:\n\n{str(e)}")
    
    def verify_signature(self):
        """Ověří podpis"""
        if not self.selected_zip:
            messagebox.showwarning("Varování", "Nejprve vyberte ZIP!")
            self.log("Pokus o ověření bez výběru ZIP", "WARNING")
            return
        
        if not self.rsa.public_key:
            messagebox. showwarning("Varování", "Nejprve načtěte veřejný klíč!")
            self.log("Pokus o ověření bez načtení klíče", "WARNING")
            return
        
        try:
            self.update_verify_status("⏳ Ověřuji podpis...", "INFO")
            self.log("Zahájeno ověřování podpisu", "INFO")
            
            with tempfile.TemporaryDirectory() as temp_dir:
                with zipfile.ZipFile(self.selected_zip, 'r') as zipf:
                    zipf.extractall(temp_dir)
                
                all_files = []
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        if file.startswith('.') or file.startswith('__'):
                            continue
                        full_path = os.path.join(root, file)
                        all_files.append((file, full_path))
                
                sign_files = [(n, p) for n, p in all_files if n.endswith('.sign')]
                other_files = [(n, p) for n, p in all_files if not n.endswith('.sign')]
                
                if not sign_files: 
                    raise ValueError("ZIP neobsahuje . sign soubor!")
                
                if not other_files:
                    raise ValueError("ZIP neobsahuje původní soubor!")
                
                sign_name, sign_file = sign_files[0]
                original_name, original_file = other_files[0]
                
                with open(sign_file, 'r', encoding='utf-8') as f:
                    signature = f. read().strip()
                
                is_valid = self.rsa. verify_signature(original_file, signature)
                
                if is_valid:
                    self.update_verify_status(
                        f"✅ PODPIS JE PLATNÝ!\n📄 {original_name}\n🔒 Integrita zachována",
                        "SUCCESS"
                    )
                    self.log(f"Podpis je PLATNÝ:  {original_name}", "SUCCESS")
                    
                    messagebox.showinfo(
                        "✅ Ověření úspěšné",
                        f"Podpis je PLATNÝ!\n\n"
                        f"📄 {original_name}\n"
                        f"✅ Soubor nebyl změněn\n"
                        f"🔒 Integrita dat je zachována"
                    )
                else:
                    self. update_verify_status(
                        f"❌ PODPIS NENÍ PLATNÝ!\n📄 {original_name}\n⚠️ Soubor byl změněn",
                        "ERROR"
                    )
                    self.log(f"Podpis NENÍ PLATNÝ: {original_name}", "ERROR")
                    
                    messagebox.showwarning(
                        "❌ Ověření selhalo",
                        f"Podpis NENÍ platný!\n\n"
                        f"📄 {original_name}\n"
                        f"⚠️ Soubor byl změněn\n"
                        f"❌ Integrita dat není zaručena!"
                    )
        
        except Exception as e: 
            self.update_verify_status(f"❌ CHYBA\n{str(e)[:50]}...", "ERROR")
            self.log(f"CHYBA při ověřování:  {str(e)}", "ERROR")
            messagebox.showerror("Chyba", f"Chyba při ověřování:\n\n{str(e)}")


def main():
    """Spuštění aplikace"""
    root = tk. Tk()
    app = DSAApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()