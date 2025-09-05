import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import pyperclip
from PIL import Image, ImageTk
import hashlib
import secrets
import string

class PasswordManager:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Gerenciador de Senhas FG")
        self.root.geometry("800x550")
        self.root.configure(bg="#1e1e1e")
        self.root.resizable(True, True)
        self.root.minsize(650, 450)
        
        try:
            if os.path.exists("fg.png"):
                icon = tk.PhotoImage(file="fg.png")
                self.root.iconphoto(True, icon)
        except:
            pass
        
        try:
            import ctypes
            from ctypes import wintypes
            
            self.root.update()
            
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            hwnd = ctypes.windll.user32.FindWindowW(None, self.root.title())
            if hwnd:
                value = ctypes.c_int(1)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
                    ctypes.byref(value), ctypes.sizeof(value)
                )
                self.root.update_idletasks()
        except Exception as e:
            pass
        
        self.root.after(200, lambda: self.apply_dark_theme(self.root))
        
        self.colors = {
            'dark_gray': '#1e1e1e',
            'medium_gray': '#2d2d2d',
            'light_gray': '#3c3c3c',
            'ice_white': '#f0f0f0',
            'text_white': '#ffffff',
            'accent': '#0078d4',
            'success': '#107c10',
            'warning': '#ff8c00',
            'danger': '#d13438'
        }
        
        self.master_password = None
        self.cipher_suite = None
        self.data_file = "passwords.enc"
        self.passwords = {}
        
        self.setup_styles()
        self.setup_modern_button_styles()
        
        if os.path.exists(self.data_file):
            self.show_login_screen()
        else:
            self.show_setup_screen()
    
    def apply_dark_theme(self, window):
        """Aplica tema escuro do Windows a uma janela"""
        try:
            import ctypes
            from ctypes import wintypes
            
            window.update()
            window.after(100, lambda: self._set_dark_theme(window))
            
        except Exception as e:
            pass
    
    def _set_dark_theme(self, window):
        """Método interno para aplicar o tema escuro"""
        try:
            import ctypes
            
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            hwnd = ctypes.windll.user32.FindWindowW(None, window.title())
            if hwnd:
                value = ctypes.c_int(1)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
                    ctypes.byref(value), ctypes.sizeof(value)
                )
                window.update_idletasks()
        except:
            pass
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Dark.TFrame', background=self.colors['dark_gray'])
        style.configure('Dark.TLabel', background=self.colors['dark_gray'], 
                       foreground=self.colors['ice_white'], font=('Segoe UI', 10))
        style.configure('Dark.TButton', background=self.colors['medium_gray'],
                       foreground=self.colors['ice_white'], font=('Segoe UI', 10))
        style.map('Dark.TButton', background=[('active', self.colors['light_gray'])])
        style.configure('Dark.TEntry', fieldbackground=self.colors['medium_gray'],
                       foreground=self.colors['ice_white'], insertcolor=self.colors['ice_white'])
    
    def setup_modern_button_styles(self):
        self.button_styles = {
            'primary': {
                'bg': self.colors['accent'], 'fg': self.colors['text_white'],
                'font': ('Segoe UI', 11, 'bold'), 'relief': 'flat', 'bd': 0,
                'padx': 20, 'pady': 8, 'cursor': 'hand2'
            },
            'success': {
                'bg': self.colors['success'], 'fg': self.colors['text_white'],
                'font': ('Segoe UI', 10, 'bold'), 'relief': 'flat', 'bd': 0,
                'padx': 15, 'pady': 6, 'cursor': 'hand2'
            },
            'warning': {
                'bg': self.colors['warning'], 'fg': self.colors['text_white'],
                'font': ('Segoe UI', 10, 'bold'), 'relief': 'flat', 'bd': 0,
                'padx': 15, 'pady': 6, 'cursor': 'hand2'
            },
            'danger': {
                'bg': self.colors['danger'], 'fg': self.colors['text_white'],
                'font': ('Segoe UI', 10, 'bold'), 'relief': 'flat', 'bd': 0,
                'padx': 15, 'pady': 6, 'cursor': 'hand2'
            },
            'secondary': {
                'bg': self.colors['light_gray'], 'fg': self.colors['ice_white'],
                'font': ('Segoe UI', 10), 'relief': 'flat', 'bd': 0,
                'padx': 15, 'pady': 6, 'cursor': 'hand2'
            },
            'sidebar': {
                'bg': self.colors['light_gray'], 'fg': self.colors['ice_white'],
                'font': ('Segoe UI', 11), 'relief': 'flat', 'bd': 0,
                'padx': 20, 'pady': 12, 'cursor': 'hand2'
            }
        }
    
    def create_modern_button(self, parent, text, command, style='primary', **kwargs):
        btn_style = self.button_styles[style].copy()
        btn_style.update(kwargs)
        btn = tk.Button(parent, text=text, command=command, **btn_style)
        
        def on_enter(e):
            if style == 'primary': btn.configure(bg='#0099ff')
            elif style == 'success': btn.configure(bg='#66bb6a')
            elif style == 'warning': btn.configure(bg='#ffb74d')
            elif style == 'danger': btn.configure(bg='#f66')
            elif style == 'secondary': btn.configure(bg=self.colors['medium_gray'])
            elif style == 'sidebar': btn.configure(bg=self.colors['accent'])
        
        def on_leave(e):
            btn.configure(bg=btn_style['bg'])
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn
    
    def generate_key(self, password, salt):
        password = password.encode()
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000)
        key = base64.urlsafe_b64encode(kdf.derive(password))
        return key
    
    def setup_encryption(self, password):
        salt = os.urandom(16)
        key = self.generate_key(password, salt)
        self.cipher_suite = Fernet(key)
        with open("salt.bin", "wb") as f:
            f.write(salt)
    
    def load_encryption(self, password):
        try:
            with open("salt.bin", "rb") as f:
                salt = f.read()
            key = self.generate_key(password, salt)
            self.cipher_suite = Fernet(key)
            return True
        except:
            return False
    
    def save_passwords(self):
        try:
            data = json.dumps(self.passwords).encode()
            encrypted_data = self.cipher_suite.encrypt(data)
            with open(self.data_file, "wb") as f:
                f.write(encrypted_data)
            return True
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar dados: {e}")
            return False
    
    def load_passwords(self):
        try:
            with open(self.data_file, "rb") as f:
                encrypted_data = f.read()
            decrypted_data = self.cipher_suite.decrypt(encrypted_data)
            self.passwords = json.loads(decrypted_data.decode())
            return True
        except:
            messagebox.showerror("Erro", "Senha mestra incorreta ou arquivo corrompido")
            return False
    
    def load_logo(self, parent):
        try:
            if os.path.exists("fg.png"):
                img = Image.open("fg.png")
                img = img.resize((80, 80), Image.Resampling.LANCZOS)
                self.logo_image = ImageTk.PhotoImage(img)
                logo_label = tk.Label(parent, image=self.logo_image, bg=self.colors['dark_gray'])
                logo_label.pack(pady=20)
        except:
            pass
    
    def show_setup_screen(self):
        self.clear_window()
        main_frame = tk.Frame(self.root, bg=self.colors['dark_gray'])
        main_frame.pack(expand=True, fill='both')
        
        canvas = tk.Canvas(main_frame, bg=self.colors['dark_gray'], highlightthickness=0)
        scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['dark_gray'])
        
        def configure_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        def configure_canvas_width(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        scrollable_frame.bind("<Configure>", configure_scroll_region)
        canvas.bind("<Configure>", configure_canvas_width)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        
        center_container = tk.Frame(scrollable_frame, bg=self.colors['dark_gray'])
        center_container.pack(expand=True, fill='both', padx=10, pady=10)
        
        self.load_logo(center_container)
        
        title_label = tk.Label(center_container, text="Configuração Inicial", 
                              font=('Segoe UI', 18, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        title_label.pack(pady=(10, 5))
        
        subtitle_label = tk.Label(center_container, text="Crie uma senha mestra para proteger seus dados",
                                 font=('Segoe UI', 10),
                                 fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        subtitle_label.pack(pady=(0, 15))
        
        form_frame = tk.Frame(center_container, bg=self.colors['medium_gray'], padx=30, pady=20)
        form_frame.pack(pady=10, padx=40, fill='x')
        
        tk.Label(form_frame, text="Senha Mestra:", font=('Segoe UI', 11, 'bold'),
                fg=self.colors['ice_white'], bg=self.colors['medium_gray']).pack(anchor='w', pady=(0, 4))
        
        self.setup_password_entry = tk.Entry(form_frame, show="*", font=('Segoe UI', 11),
                                           bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                           insertbackground=self.colors['ice_white'],
                                           relief='flat', bd=2)
        self.setup_password_entry.pack(fill='x', pady=(0, 12), ipady=4)
        
        tk.Label(form_frame, text="Confirmar Senha:", font=('Segoe UI', 11, 'bold'),
                fg=self.colors['ice_white'], bg=self.colors['medium_gray']).pack(anchor='w', pady=(0, 4))
        
        self.confirm_password_entry = tk.Entry(form_frame, show="*", font=('Segoe UI', 11),
                                             bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                             insertbackground=self.colors['ice_white'],
                                             relief='flat', bd=2)
        self.confirm_password_entry.pack(fill='x', pady=(0, 12), ipady=4)
        
        warning_label = tk.Label(form_frame, text="⚠️ Use uma senha forte",
                               font=('Segoe UI', 8), fg=self.colors['warning'], 
                               bg=self.colors['medium_gray'])
        warning_label.pack(pady=(0, 12))
        
        create_btn = self.create_modern_button(form_frame, "Iniciar Gerenciador",
                                             self.create_master_password,
                                             style='primary', 
                                             font=('Segoe UI', 12, 'bold'),
                                             pady=10)
        create_btn.pack(fill='x', pady=(5, 0))
    
    def show_login_screen(self):
        self.clear_window()
        main_frame = tk.Frame(self.root, bg=self.colors['dark_gray'])
        main_frame.pack(expand=True, fill='both')
        
        self.load_logo(main_frame)
        
        title_label = tk.Label(main_frame, text="Gerenciador de Senhas FG", 
                              font=('Segoe UI', 24, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        title_label.pack(pady=20)
        
        subtitle_label = tk.Label(main_frame, text="Digite sua senha mestra para acessar",
                                 font=('Segoe UI', 12),
                                 fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        subtitle_label.pack(pady=10)
        
        form_frame = tk.Frame(main_frame, bg=self.colors['medium_gray'], padx=40, pady=30)
        form_frame.pack(pady=30, padx=50, fill='x')
        
        tk.Label(form_frame, text="Senha Mestra:", font=('Segoe UI', 12),
                fg=self.colors['ice_white'], bg=self.colors['medium_gray']).pack(anchor='w', pady=(0, 5))
        
        self.login_password_entry = tk.Entry(form_frame, show="*", font=('Segoe UI', 12),
                                           bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                           insertbackground=self.colors['ice_white'])
        self.login_password_entry.pack(fill='x', pady=(0, 20))
        self.login_password_entry.bind('<Return>', lambda e: self.login())
        
        login_btn = self.create_modern_button(form_frame, "Entrar", self.login,
                                            style='primary', pady=12)
        login_btn.pack(fill='x')
        
        self.login_password_entry.focus()
    
    def create_master_password(self):
        password = self.setup_password_entry.get()
        confirm = self.confirm_password_entry.get()
        
        if not password:
            messagebox.showerror("Erro", "Digite uma senha mestra")
            return
        
        if len(password) < 4:
            messagebox.showerror("Erro", "A senha deve ter pelo menos 4 caracteres")
            return
        
        if password != confirm:
            messagebox.showerror("Erro", "As senhas não coincidem")
            return
        
        self.setup_encryption(password)
        self.master_password = password
        self.passwords = {}
        self.save_passwords()
        
        messagebox.showinfo("Sucesso", "Gerenciador de senhas criado com sucesso!")
        self.show_main_screen()
    
    def login(self):
        password = self.login_password_entry.get()
        
        if not password:
            messagebox.showerror("Erro", "Digite sua senha mestra")
            return
        
        if self.load_encryption(password):
            if self.load_passwords():
                self.master_password = password
                self.show_main_screen()
            else:
                self.login_password_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Erro", "Senha mestra incorreta")
            self.login_password_entry.delete(0, tk.END)
    
    def show_main_screen(self):
        self.clear_window()
        
        sidebar_frame = tk.Frame(self.root, bg=self.colors['medium_gray'], width=200)
        sidebar_frame.pack(side='left', fill='y')
        sidebar_frame.pack_propagate(False)
        
        header_frame = tk.Frame(sidebar_frame, bg=self.colors['medium_gray'])
        header_frame.pack(fill='x', padx=20, pady=20)
        
        try:
            if os.path.exists("fg.png"):
                img = Image.open("fg.png")
                img = img.resize((40, 40), Image.Resampling.LANCZOS)
                self.small_logo = ImageTk.PhotoImage(img)
                logo_label = tk.Label(header_frame, image=self.small_logo, bg=self.colors['medium_gray'])
                logo_label.pack(side='left')
        except:
            pass
        
        title_label = tk.Label(header_frame, text="FG Manager", font=('Segoe UI', 12, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        title_label.pack(side='left', padx=(10, 0))
        
        nav_frame = tk.Frame(sidebar_frame, bg=self.colors['medium_gray'])
        nav_frame.pack(fill='x', padx=10, pady=20)
        
        self.create_modern_button(nav_frame, "🏠 Suas Senhas", 
                                 self.show_passwords_screen, style='sidebar').pack(fill='x', pady=2)
        self.create_modern_button(nav_frame, "➕ Adicionar Senha", 
                                 self.show_add_password_screen, style='sidebar').pack(fill='x', pady=2)
        self.create_modern_button(nav_frame, "🎲 Criar Senha", 
                                 self.show_password_generator_screen, style='sidebar').pack(fill='x', pady=2)
        self.create_modern_button(nav_frame, "🔧 Configurações", 
                                 self.show_settings_screen, style='sidebar').pack(fill='x', pady=2)
        
        self.content_frame = tk.Frame(self.root, bg=self.colors['dark_gray'])
        self.content_frame.pack(side='right', fill='both', expand=True)
        
        self.show_passwords_screen()
    
    def show_passwords_screen(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.content_frame, bg=self.colors['dark_gray'])
        header_frame.pack(fill='x', padx=30, pady=20)
        
        title_label = tk.Label(header_frame, text="Suas Senhas", font=('Segoe UI', 18, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        title_label.pack(side='left')
        
        refresh_btn = self.create_modern_button(header_frame, "🔄 Atualizar", 
                                               self.show_passwords_screen, style='secondary')
        refresh_btn.pack(side='right')
        
        if not self.passwords:
            empty_frame = tk.Frame(self.content_frame, bg=self.colors['dark_gray'])
            empty_frame.pack(expand=True)
            
            tk.Label(empty_frame, text="😴", font=('Segoe UI', 48),
                    fg=self.colors['ice_white'], bg=self.colors['dark_gray']).pack(pady=20)
            tk.Label(empty_frame, text="Nenhuma senha encontrada", font=('Segoe UI', 16),
                    fg=self.colors['ice_white'], bg=self.colors['dark_gray']).pack()
            tk.Label(empty_frame, text="Adicione uma nova senha para começar", font=('Segoe UI', 10),
                    fg=self.colors['ice_white'], bg=self.colors['dark_gray']).pack(pady=10)
            
            add_btn = self.create_modern_button(empty_frame, "Adicionar Primeira Senha", 
                                              self.show_add_password_screen, style='primary')
            add_btn.pack(pady=20)
        else:
            scroll_frame = tk.Frame(self.content_frame, bg=self.colors['dark_gray'])
            scroll_frame.pack(fill='both', expand=True, padx=30, pady=(0, 30))
            
            canvas = tk.Canvas(scroll_frame, bg=self.colors['dark_gray'], highlightthickness=0)
            scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.colors['dark_gray'])
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            for i, (service, data) in enumerate(self.passwords.items()):
                self.create_password_card(scrollable_frame, service, data, i)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
    
    def create_password_card(self, parent, service, data, index):
        card_frame = tk.Frame(parent, bg=self.colors['medium_gray'], relief='flat', bd=1)
        card_frame.pack(fill='x', pady=5, padx=5)
        
        main_frame = tk.Frame(card_frame, bg=self.colors['medium_gray'])
        main_frame.pack(fill='x', padx=20, pady=15)
        
        left_frame = tk.Frame(main_frame, bg=self.colors['medium_gray'])
        left_frame.pack(side='left', fill='both', expand=True)
        
        service_label = tk.Label(left_frame, text=service, font=('Segoe UI', 14, 'bold'),
                                fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        service_label.pack(anchor='w')
        
        email_label = tk.Label(left_frame, text=f"Email: {data['email']}", font=('Segoe UI', 10),
                              fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        email_label.pack(anchor='w', pady=(2, 0))
        
        pass_frame = tk.Frame(left_frame, bg=self.colors['medium_gray'])
        pass_frame.pack(anchor='w', pady=(2, 0))
        
        self.password_labels = getattr(self, 'password_labels', {})
        self.password_visible = getattr(self, 'password_visible', {})
        
        if index not in self.password_visible:
            self.password_visible[index] = False
        
        password_text = data['password'] if self.password_visible[index] else '•' * len(data['password'])
        password_label = tk.Label(pass_frame, text=f"Senha: {password_text}", font=('Segoe UI', 10),
                                 fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        password_label.pack(side='left')
        
        self.password_labels[index] = (password_label, data['password'])
        
        toggle_btn = tk.Button(pass_frame, text="👁️" if not self.password_visible[index] else "🙈",
                              command=lambda idx=index: self.toggle_card_password(idx),
                              bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                              font=('Segoe UI', 8), relief='flat', bd=0, cursor='hand2',
                              padx=5, pady=2)
        toggle_btn.pack(side='left', padx=(10, 0))
        
        right_frame = tk.Frame(main_frame, bg=self.colors['medium_gray'])
        right_frame.pack(side='right')
        
        copy_btn = self.create_modern_button(right_frame, "Copiar", 
                                           lambda s=service: self.copy_password(s),
                                           style='secondary', padx=10, pady=6, font=('Segoe UI', 9))
        copy_btn.pack(side='left', padx=(0, 5))
        
        edit_btn = self.create_modern_button(right_frame, "Editar", 
                                           lambda s=service: self.edit_password(s),
                                           style='warning', padx=10, pady=6, font=('Segoe UI', 9))
        edit_btn.pack(side='left', padx=(0, 5))
        
        delete_btn = self.create_modern_button(right_frame, "Excluir", 
                                             lambda s=service: self.delete_password(s),
                                             style='danger', padx=10, pady=6, font=('Segoe UI', 9))
        delete_btn.pack(side='left')
    
    def toggle_card_password(self, index):
        if index in self.password_labels:
            label, password = self.password_labels[index]
            self.password_visible[index] = not self.password_visible[index]
            
            if self.password_visible[index]:
                label.config(text=f"Senha: {password}")
            else:
                label.config(text=f"Senha: {'•' * len(password)}")
            
            self.show_passwords_screen()
    
    def show_add_password_screen(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.content_frame, bg=self.colors['dark_gray'])
        header_frame.pack(fill='x', padx=30, pady=20)
        
        title_label = tk.Label(header_frame, text="Adicionar Nova Senha", font=('Segoe UI', 18, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        title_label.pack(side='left')
        
        form_frame = tk.Frame(self.content_frame, bg=self.colors['medium_gray'])
        form_frame.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        inner_frame = tk.Frame(form_frame, bg=self.colors['medium_gray'])
        inner_frame.place(relx=0.5, rely=0.5, anchor='center', width=500, height=400)
        
        tk.Label(inner_frame, text="Serviço/Site:", font=('Segoe UI', 12),
                fg=self.colors['ice_white'], bg=self.colors['medium_gray']).pack(anchor='w', pady=(0, 5))
        self.service_entry = tk.Entry(inner_frame, font=('Segoe UI', 12),
                                     bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                     insertbackground=self.colors['ice_white'])
        self.service_entry.pack(fill='x', pady=(0, 15))
        
        tk.Label(inner_frame, text="Email/Usuário:", font=('Segoe UI', 12),
                fg=self.colors['ice_white'], bg=self.colors['medium_gray']).pack(anchor='w', pady=(0, 5))
        self.email_entry = tk.Entry(inner_frame, font=('Segoe UI', 12),
                                   bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                   insertbackground=self.colors['ice_white'])
        self.email_entry.pack(fill='x', pady=(0, 15))
        
        tk.Label(inner_frame, text="Senha:", font=('Segoe UI', 12),
                fg=self.colors['ice_white'], bg=self.colors['medium_gray']).pack(anchor='w', pady=(0, 5))
        
        password_frame = tk.Frame(inner_frame, bg=self.colors['medium_gray'])
        password_frame.pack(fill='x', pady=(0, 15))
        
        self.password_entry = tk.Entry(password_frame, show="*", font=('Segoe UI', 12),
                                      bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                      insertbackground=self.colors['ice_white'])
        self.password_entry.pack(side='left', fill='x', expand=True)
        
        self.password_show = False
        self.toggle_btn = tk.Button(password_frame, text="👁️",
                                   command=self.toggle_password_visibility,
                                   bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                   font=('Segoe UI', 10), relief='flat', bd=0, cursor='hand2',
                                   padx=8, pady=6)
        self.toggle_btn.pack(side='right', padx=(5, 0))
        
        generate_btn = self.create_modern_button(inner_frame, "🎲 Gerar Senha Segura", 
                                               self.generate_password, style='secondary')
        generate_btn.pack(pady=(0, 20))
        
        button_frame = tk.Frame(inner_frame, bg=self.colors['medium_gray'])
        button_frame.pack(fill='x', pady=20)
        
        cancel_btn = self.create_modern_button(button_frame, "Cancelar", 
                                             self.show_passwords_screen, style='secondary')
        cancel_btn.pack(side='left', padx=(0, 10))
        
        save_btn = self.create_modern_button(button_frame, "Salvar Senha", 
                                           self.save_new_password, style='primary')
        save_btn.pack(side='right')
    
    def toggle_password_visibility(self):
        if self.password_show:
            self.password_entry.config(show="*")
            self.toggle_btn.config(text="👁️")
            self.password_show = False
        else:
            self.password_entry.config(show="")
            self.toggle_btn.config(text="🙈")
            self.password_show = True
    
    def generate_password(self):
        length = 16
        characters = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(secrets.choice(characters) for _ in range(length))
        
        current_state = self.password_entry.cget('show')
        self.password_entry.config(show="")
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, password)
        self.password_entry.config(show=current_state)
        
        if not self.password_show:
            self.toggle_password_visibility()
    
    def save_new_password(self):
        service = self.service_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        
        if not service or not email or not password:
            messagebox.showerror("Erro", "Todos os campos são obrigatórios")
            return
        
        if service in self.passwords:
            if not messagebox.askyesno("Confirmação", f"Já existe uma senha para {service}. Deseja substituir?"):
                return
        
        self.passwords[service] = {"email": email, "password": password}
        
        if self.save_passwords():
            messagebox.showinfo("Sucesso", "Senha salva com sucesso!")
            self.show_passwords_screen()
        else:
            messagebox.showerror("Erro", "Erro ao salvar a senha")
    
    def copy_password(self, service):
        if service in self.passwords:
            pyperclip.copy(self.passwords[service]["password"])
            messagebox.showinfo("Sucesso", f"Senha de {service} copiada para a área de transferência!")
    
    def edit_password(self, service):
        if service not in self.passwords:
            return
        
        data = self.passwords[service]
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title(f"Editar - {service}")
        edit_window.geometry("500x400")
        edit_window.configure(bg=self.colors['dark_gray'])
        edit_window.resizable(False, False)
        edit_window.transient(self.root)
        edit_window.grab_set()
        
        self.apply_dark_theme(edit_window)
        
        main_frame = tk.Frame(edit_window, bg=self.colors['medium_gray'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title_label = tk.Label(main_frame, text=f"Editando: {service}", font=('Segoe UI', 16, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        title_label.pack(pady=(0, 20))
        
        tk.Label(main_frame, text="Email/Usuário:", font=('Segoe UI', 12),
                fg=self.colors['ice_white'], bg=self.colors['medium_gray']).pack(anchor='w', pady=(0, 5))
        email_entry = tk.Entry(main_frame, font=('Segoe UI', 12),
                              bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                              insertbackground=self.colors['ice_white'])
        email_entry.pack(fill='x', pady=(0, 15))
        email_entry.insert(0, data['email'])
        
        tk.Label(main_frame, text="Senha:", font=('Segoe UI', 12),
                fg=self.colors['ice_white'], bg=self.colors['medium_gray']).pack(anchor='w', pady=(0, 5))
        
        password_frame = tk.Frame(main_frame, bg=self.colors['medium_gray'])
        password_frame.pack(fill='x', pady=(0, 15))
        
        password_entry = tk.Entry(password_frame, font=('Segoe UI', 12),
                                 bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                 insertbackground=self.colors['ice_white'])
        password_entry.pack(side='left', fill='x', expand=True)
        password_entry.insert(0, data['password'])
        
        show_password = tk.BooleanVar(value=True)
        
        def toggle_edit_password():
            if show_password.get():
                password_entry.config(show="")
                toggle_btn.config(text="🙈")
            else:
                password_entry.config(show="*")
                toggle_btn.config(text="👁️")
                show_password.set(False)
        
        toggle_btn = tk.Button(password_frame, text="🙈",
                              command=lambda: [show_password.set(not show_password.get()), toggle_edit_password()],
                              bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                              font=('Segoe UI', 10), relief='flat', bd=0, cursor='hand2',
                              padx=8, pady=6)
        toggle_btn.pack(side='right', padx=(5, 0))
        
        def save_changes():
            new_email = email_entry.get().strip()
            new_password = password_entry.get()
            
            if not new_email or not new_password:
                messagebox.showerror("Erro", "Todos os campos são obrigatórios")
                return
            
            self.passwords[service] = {"email": new_email, "password": new_password}
            
            if self.save_passwords():
                messagebox.showinfo("Sucesso", "Senha atualizada com sucesso!")
                edit_window.destroy()
                self.show_passwords_screen()
            else:
                messagebox.showerror("Erro", "Erro ao salvar alterações")
        
        button_frame = tk.Frame(main_frame, bg=self.colors['medium_gray'])
        button_frame.pack(fill='x', pady=20)
        
        cancel_btn = self.create_modern_button(button_frame, "Cancelar", 
                                             edit_window.destroy, style='secondary')
        cancel_btn.pack(side='left', padx=(0, 10))
        
        save_btn = self.create_modern_button(button_frame, "Salvar Alterações", 
                                           save_changes, style='primary')
        save_btn.pack(side='right')
        
        edit_window.focus()
    
    def delete_password(self, service):
        if messagebox.askyesno("Confirmação", f"Tem certeza que deseja excluir a senha de {service}?"):
            del self.passwords[service]
            if self.save_passwords():
                messagebox.showinfo("Sucesso", f"Senha de {service} excluída com sucesso!")
                self.show_passwords_screen()
            else:
                messagebox.showerror("Erro", "Erro ao excluir a senha")
    
    def show_password_generator_screen(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.content_frame, bg=self.colors['dark_gray'])
        header_frame.pack(fill='x', padx=20, pady=(15, 10))
        
        title_label = tk.Label(header_frame, text="🎲 Gerador de Senhas", font=('Segoe UI', 18, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        title_label.pack(side='left')
        
        main_container = tk.Frame(self.content_frame, bg=self.colors['dark_gray'])
        main_container.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        result_frame = tk.Frame(main_container, bg=self.colors['medium_gray'], 
                               relief='raised', bd=1, padx=20, pady=15)
        result_frame.pack(fill='x', pady=(0, 15))
        
        password_label = tk.Label(result_frame, text="🔐 Senha Gerada:", 
                                 font=('Segoe UI', 12, 'bold'),
                                 fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        password_label.pack(anchor='w', pady=(0, 8))
        
        password_display_frame = tk.Frame(result_frame, bg=self.colors['medium_gray'])
        password_display_frame.pack(fill='x', pady=(0, 10))
        
        self.generated_password_entry = tk.Entry(password_display_frame, 
                                                font=('Consolas', 11, 'bold'),
                                                bg=self.colors['light_gray'], 
                                                fg=self.colors['accent'],
                                                insertbackground=self.colors['ice_white'], 
                                                state='readonly',
                                                relief='flat',
                                                bd=3)
        self.generated_password_entry.pack(side='left', fill='x', expand=True, padx=(0, 8))
        
        copy_btn = self.create_modern_button(password_display_frame, "📋",
                                           self.copy_generated_password, style='success',
                                           padx=8, pady=6, font=('Segoe UI', 9))
        copy_btn.pack(side='right')
        
        info_frame = tk.Frame(result_frame, bg=self.colors['dark_gray'], 
                             relief='flat', bd=1, padx=10, pady=8)
        info_frame.pack(fill='x')
        
        self.strength_label = tk.Label(info_frame, text="💪 Força: Muito Forte", 
                                      font=('Segoe UI', 9, 'bold'),
                                      fg=self.colors['success'], bg=self.colors['dark_gray'])
        self.strength_label.pack(anchor='w')
        
        self.info_label = tk.Label(info_frame, text="ℹ️ 16 caracteres | 4 tipos", 
                                  font=('Segoe UI', 8),
                                  fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        self.info_label.pack(anchor='w', pady=(2, 0))
        
        config_frame = tk.Frame(main_container, bg=self.colors['medium_gray'], 
                               relief='raised', bd=1, padx=20, pady=15)
        config_frame.pack(fill='x')
        
        config_title = tk.Label(config_frame, text="⚙️ Configurações", 
                               font=('Segoe UI', 12, 'bold'),
                               fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        config_title.pack(anchor='w', pady=(0, 12))
        
        columns_frame = tk.Frame(config_frame, bg=self.colors['medium_gray'])
        columns_frame.pack(fill='x')
        
        left_column = tk.Frame(columns_frame, bg=self.colors['medium_gray'])
        left_column.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        size_section = tk.Frame(left_column, bg=self.colors['light_gray'], 
                               relief='flat', bd=1, padx=12, pady=10)
        size_section.pack(fill='x', pady=(0, 10))
        
        size_header = tk.Frame(size_section, bg=self.colors['light_gray'])
        size_header.pack(fill='x', pady=(0, 5))
        
        tk.Label(size_header, text="📏 Tamanho", 
                font=('Segoe UI', 10, 'bold'),
                fg=self.colors['ice_white'], bg=self.colors['light_gray']).pack(side='left')
        
        self.size_var = tk.IntVar(value=16)
        self.size_display = tk.Label(size_header, text="16", 
                                    font=('Segoe UI', 10, 'bold'),
                                    fg=self.colors['accent'], bg=self.colors['light_gray'])
        self.size_display.pack(side='right')
        
        size_scale = tk.Scale(size_section, from_=4, to=32, orient='horizontal',
                             variable=self.size_var, 
                             bg=self.colors['light_gray'],
                             fg=self.colors['ice_white'], 
                             font=('Segoe UI', 8),
                             highlightthickness=0, 
                             troughcolor=self.colors['medium_gray'],
                             activebackground=self.colors['accent'],
                             sliderlength=15,
                             sliderrelief='flat',
                             showvalue=0)
        size_scale.pack(fill='x', padx=5)
        
        def update_size_display(val):
            self.size_display.config(text=f"{val}")
            self.generate_custom_password()
        
        size_scale.configure(command=update_size_display)
        
        chars_section = tk.Frame(left_column, bg=self.colors['light_gray'], 
                                relief='flat', bd=1, padx=12, pady=10)
        chars_section.pack(fill='x')
        
        tk.Label(chars_section, text="🔤 Caracteres", 
                font=('Segoe UI', 10, 'bold'),
                fg=self.colors['ice_white'], bg=self.colors['light_gray']).pack(anchor='w', pady=(0, 5))
        
        self.uppercase_var = tk.BooleanVar(value=True)
        self.lowercase_var = tk.BooleanVar(value=True)
        self.numbers_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=True)
        
        checkbox_style = {
            'bg': self.colors['light_gray'], 
            'fg': self.colors['ice_white'],
            'font': ('Segoe UI', 9), 
            'selectcolor': self.colors['accent'],
            'activebackground': self.colors['light_gray'],
            'activeforeground': self.colors['ice_white']
        }
        
        def on_checkbox_change():
            self.generate_custom_password()
        
        cb_grid = tk.Frame(chars_section, bg=self.colors['light_gray'])
        cb_grid.pack(fill='x')
        
        cb1 = tk.Checkbutton(cb_grid, text="🔠 A-Z", 
                            variable=self.uppercase_var, command=on_checkbox_change, **checkbox_style)
        cb1.grid(row=0, column=0, sticky='w', padx=(0, 5))
        
        cb2 = tk.Checkbutton(cb_grid, text="🔡 a-z", 
                            variable=self.lowercase_var, command=on_checkbox_change, **checkbox_style)
        cb2.grid(row=0, column=1, sticky='w')
        
        cb3 = tk.Checkbutton(cb_grid, text="🔢 0-9", 
                            variable=self.numbers_var, command=on_checkbox_change, **checkbox_style)
        cb3.grid(row=1, column=0, sticky='w', padx=(0, 5))
        
        cb4 = tk.Checkbutton(cb_grid, text="🔣 @#$", 
                            variable=self.symbols_var, command=on_checkbox_change, **checkbox_style)
        cb4.grid(row=1, column=1, sticky='w')
        
        right_column = tk.Frame(columns_frame, bg=self.colors['medium_gray'])
        right_column.pack(side='right', fill='x', expand=True, padx=(10, 0))
        
        preset_section = tk.Frame(right_column, bg=self.colors['light_gray'], 
                                 relief='flat', bd=1, padx=12, pady=10)
        preset_section.pack(fill='x', pady=(0, 10))
        
        tk.Label(preset_section, text="⚡ Presets", 
                font=('Segoe UI', 10, 'bold'),
                fg=self.colors['ice_white'], bg=self.colors['light_gray']).pack(anchor='w', pady=(0, 5))
        
        self.create_modern_button(preset_section, "Simples", 
                                 lambda: self.apply_preset('simple'), style='secondary',
                                 font=('Segoe UI', 8)).pack(fill='x', pady=1)
        self.create_modern_button(preset_section, "Forte", 
                                 lambda: self.apply_preset('strong'), style='warning',
                                 font=('Segoe UI', 8)).pack(fill='x', pady=1)
        self.create_modern_button(preset_section, "Ultra", 
                                 lambda: self.apply_preset('ultra'), style='danger',
                                 font=('Segoe UI', 8)).pack(fill='x', pady=1)
        
        generate_section = tk.Frame(right_column, bg=self.colors['light_gray'], 
                                   relief='flat', bd=1, padx=12, pady=10)
        generate_section.pack(fill='x')
        
        generate_btn = self.create_modern_button(generate_section, "🎲 Gerar Nova",
                                               self.generate_custom_password, style='primary',
                                               font=('Segoe UI', 10, 'bold'))
        generate_btn.pack(fill='x')
        
        self.generate_custom_password()
    
    def generate_custom_password(self):
        """Gera uma senha personalizada baseada nas configurações"""
        length = self.size_var.get()
        
        characters = ""
        char_types = 0
        
        if self.uppercase_var.get():
            characters += string.ascii_uppercase
            char_types += 1
        if self.lowercase_var.get():
            characters += string.ascii_lowercase
            char_types += 1
        if self.numbers_var.get():
            characters += string.digits
            char_types += 1
        if self.symbols_var.get():
            characters += "!@#$%^&*"
            char_types += 1
        
        if not characters:
            messagebox.showwarning("Aviso", "Selecione pelo menos um tipo de caractere!")
            return
        
        password = ''.join(secrets.choice(characters) for _ in range(length))
        
        self.generated_password_entry.config(state='normal')
        self.generated_password_entry.delete(0, tk.END)
        self.generated_password_entry.insert(0, password)
        self.generated_password_entry.config(state='readonly')
        
        self.update_password_info(length, char_types)
    
    def update_password_info(self, length, char_types):
        """Atualiza as informações de força da senha"""
        if length >= 20 and char_types >= 4:
            strength = "💪 Força: Excelente"
            color = self.colors['success']
        elif length >= 16 and char_types >= 3:
            strength = "💪 Força: Muito Forte"
            color = self.colors['success']
        elif length >= 12 and char_types >= 3:
            strength = "💪 Força: Forte"
            color = self.colors['warning']
        elif length >= 8 and char_types >= 2:
            strength = "💪 Força: Moderada"
            color = self.colors['warning']
        else:
            strength = "💪 Força: Fraca"
            color = self.colors['danger']
        
        self.strength_label.config(text=strength, fg=color)
        
        type_names = []
        if self.uppercase_var.get(): type_names.append("Maiúsculas")
        if self.lowercase_var.get(): type_names.append("Minúsculas") 
        if self.numbers_var.get(): type_names.append("Números")
        if self.symbols_var.get(): type_names.append("Símbolos")
        
        info_text = f"ℹ️ {length} caracteres | {len(type_names)} tipos: {', '.join(type_names)}"
        self.info_label.config(text=info_text)
    
    def apply_preset(self, preset_type):
        """Aplica configurações predefinidas"""
        if preset_type == 'simple':
            self.size_var.set(8)
            self.uppercase_var.set(True)
            self.lowercase_var.set(True)
            self.numbers_var.set(False)
            self.symbols_var.set(False)
        elif preset_type == 'strong':
            self.size_var.set(16)
            self.uppercase_var.set(True)
            self.lowercase_var.set(True)
            self.numbers_var.set(True)
            self.symbols_var.set(False)
        elif preset_type == 'ultra':
            self.size_var.set(24)
            self.uppercase_var.set(True)
            self.lowercase_var.set(True)
            self.numbers_var.set(True)
            self.symbols_var.set(True)
        
        self.size_label.config(text=str(self.size_var.get()))
        
        self.generate_custom_password()
    
    def copy_generated_password(self):
        """Copia a senha gerada para a área de transferência"""
        password = self.generated_password_entry.get()
        if password:
            try:
                pyperclip.copy(password)
                messagebox.showinfo("Sucesso", "Senha copiada para a área de transferência!")
            except:
                messagebox.showinfo("Senha Gerada", f"Senha: {password}")
    
    def show_settings_screen(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.content_frame, bg=self.colors['dark_gray'])
        header_frame.pack(fill='x', padx=30, pady=20)
        
        title_label = tk.Label(header_frame, text="Configurações", font=('Segoe UI', 18, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['dark_gray'])
        title_label.pack(side='left')
        
        settings_frame = tk.Frame(self.content_frame, bg=self.colors['medium_gray'])
        settings_frame.pack(fill='both', expand=True, padx=30, pady=(0, 30))
        
        inner_frame = tk.Frame(settings_frame, bg=self.colors['medium_gray'])
        inner_frame.pack(expand=True, padx=50, pady=50)
        
        change_pass_btn = self.create_modern_button(inner_frame, "🔑 Alterar Senha Mestra",
                                                   self.change_master_password, style='warning')
        change_pass_btn.pack(fill='x', pady=10)
        
        export_btn = self.create_modern_button(inner_frame, "💾 Exportar Senhas",
                                              self.export_passwords, style='secondary')
        export_btn.pack(fill='x', pady=10)
        
        backup_btn = self.create_modern_button(inner_frame, "🔄 Fazer Backup",
                                              self.create_backup, style='secondary')
        backup_btn.pack(fill='x', pady=10)
        
        clear_data_btn = self.create_modern_button(inner_frame, "Apagar Todos os Dados",
                                                  self.clear_all_data, style='danger')
        clear_data_btn.pack(fill='x', pady=10)
        
        info_frame = tk.Frame(inner_frame, bg=self.colors['light_gray'])
        info_frame.pack(fill='x', pady=20)
        
        tk.Label(info_frame, text="ℹ️ Informações", font=('Segoe UI', 12, 'bold'),
                fg=self.colors['ice_white'], bg=self.colors['light_gray']).pack(pady=10)
        
        tk.Label(info_frame, text=f"Total de senhas: {len(self.passwords)}", font=('Segoe UI', 10),
                fg=self.colors['ice_white'], bg=self.colors['light_gray']).pack(pady=2)
        
        tk.Label(info_frame, text="Gerenciador de Senhas FG V1.0", font=('Segoe UI', 10),
                fg=self.colors['ice_white'], bg=self.colors['light_gray']).pack(pady=2)
        
        tk.Label(info_frame, text="Criptografia: AES-256", font=('Segoe UI', 10),
                fg=self.colors['ice_white'], bg=self.colors['light_gray']).pack(pady=2)
    
    def change_master_password(self):
        """Alterar senha mestra"""
        change_window = tk.Toplevel(self.root)
        change_window.title("Alterar Senha Mestra")
        change_window.geometry("550x500")
        change_window.configure(bg=self.colors['dark_gray'])
        change_window.resizable(False, False)
        change_window.transient(self.root)
        change_window.grab_set()
        
        change_window.update_idletasks()
        x = (change_window.winfo_screenwidth() // 2) - (change_window.winfo_width() // 2)
        y = (change_window.winfo_screenheight() // 2) - (change_window.winfo_height() // 2)
        change_window.geometry(f"+{x}+{y}")
        
        self.apply_dark_theme(change_window)
        
        main_frame = tk.Frame(change_window, bg=self.colors['medium_gray'], padx=30, pady=30)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title_label = tk.Label(main_frame, text="🔑 Alterar Senha Mestra", 
                              font=('Segoe UI', 16, 'bold'),
                              fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        title_label.pack(pady=(0, 20))
        
        current_label = tk.Label(main_frame, text="Senha Atual:", font=('Segoe UI', 12),
                                fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        current_label.pack(anchor='w', pady=(0, 5))
        
        current_entry = tk.Entry(main_frame, show="*", font=('Segoe UI', 12),
                               bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                               insertbackground=self.colors['ice_white'])
        current_entry.pack(fill='x', pady=(0, 15))
        
        new_label = tk.Label(main_frame, text="Nova Senha:", font=('Segoe UI', 12),
                            fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        new_label.pack(anchor='w', pady=(0, 5))
        
        new_entry = tk.Entry(main_frame, show="*", font=('Segoe UI', 12),
                           bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                           insertbackground=self.colors['ice_white'])
        new_entry.pack(fill='x', pady=(0, 15))
        
        confirm_label = tk.Label(main_frame, text="Confirmar Nova Senha:", font=('Segoe UI', 12),
                               fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        confirm_label.pack(anchor='w', pady=(0, 5))
        
        confirm_entry = tk.Entry(main_frame, show="*", font=('Segoe UI', 12),
                               bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                               insertbackground=self.colors['ice_white'])
        confirm_entry.pack(fill='x', pady=(0, 20))
        
        warning_label = tk.Label(main_frame, 
                               text="⚠️ Importante: Todas as senhas serão re-criptografadas com a nova senha mestra.",
                               font=('Segoe UI', 9), fg=self.colors['warning'], 
                               bg=self.colors['medium_gray'], wraplength=400, justify='left')
        warning_label.pack(pady=(0, 20))
        
        def save_new_password():
            current = current_entry.get()
            new_password = new_entry.get()
            confirm = confirm_entry.get()
            
            if not current:
                messagebox.showerror("Erro", "Digite a senha atual")
                return
            
            if current != self.master_password:
                messagebox.showerror("Erro", "Senha atual incorreta")
                current_entry.delete(0, tk.END)
                current_entry.focus()
                return
            
            if not new_password:
                messagebox.showerror("Erro", "Digite a nova senha")
                return
            
            if len(new_password) < 4:
                messagebox.showerror("Erro", "A nova senha deve ter pelo menos 4 caracteres")
                return
            
            if new_password != confirm:
                messagebox.showerror("Erro", "As senhas não coincidem")
                confirm_entry.delete(0, tk.END)
                confirm_entry.focus()
                return
            
            if new_password == current:
                messagebox.showerror("Erro", "A nova senha deve ser diferente da atual")
                return
            
            if not messagebox.askyesno("Confirmação", 
                                     "Tem certeza que deseja alterar a senha mestra?\n\n"
                                     "Esta ação irá re-criptografar todas as suas senhas."):
                return
            
            try:
                self.setup_encryption(new_password)
                self.master_password = new_password
                
                if self.save_passwords():
                    messagebox.showinfo("Sucesso", "Senha mestra alterada com sucesso!")
                    change_window.destroy()
                else:
                    messagebox.showerror("Erro", "Erro ao salvar com nova senha")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao alterar senha: {e}")
        
        button_frame = tk.Frame(main_frame, bg=self.colors['medium_gray'])
        button_frame.pack(fill='x', pady=20)
        
        cancel_btn = self.create_modern_button(button_frame, "Cancelar", 
                                             change_window.destroy, style='secondary')
        cancel_btn.pack(side='left', padx=(0, 10))
        
        save_btn = self.create_modern_button(button_frame, "Alterar Senha", 
                                           save_new_password, style='warning')
        save_btn.pack(side='right')
        
        current_entry.focus()
    
    def export_passwords(self):
        """Exportar senhas para arquivo JSON"""
        if not self.passwords:
            messagebox.showwarning("Aviso", "Não há senhas para exportar")
            return
        
        from tkinter import filedialog
        import json
        import datetime
        
        if not messagebox.askyesno("Confirmação", 
                                 f"Deseja exportar {len(self.passwords)} senhas?\n\n"
                                 "⚠️ Aviso: As senhas serão salvas em texto simples no arquivo JSON."):
            return
        
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"senhas_exportadas_{timestamp}.json"
            
            filename = filedialog.asksaveasfilename(
                title="Salvar senhas como...",
                defaultextension=".json",
                filetypes=[("Arquivos JSON", "*.json"), ("Todos os arquivos", "*.*")],
                initialvalue=default_filename
            )
            
            if filename:
                export_data = {
                    "exported_at": datetime.datetime.now().isoformat(),
                    "total_passwords": len(self.passwords),
                    "passwords": []
                }
                
                for service, data in self.passwords.items():
                    export_data["passwords"].append({
                        "service": service,
                        "email": data["email"],
                        "password": data["password"]
                    })
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo("Sucesso", 
                                  f"Senhas exportadas com sucesso!\n\n"
                                  f"Arquivo: {filename}\n"
                                  f"Total: {len(self.passwords)} senhas")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar senhas: {e}")
    
    def clear_all_data(self):
        """Apagar todos os dados e resetar o programa"""
        if not messagebox.askyesno("⚠️ ATENÇÃO - Apagar Todos os Dados", 
                                 "Esta ação irá APAGAR PERMANENTEMENTE:\n\n"
                                 "• Todas as senhas salvas\n"
                                 "• A senha mestra\n"
                                 "• Todos os backups\n"
                                 "• Todas as configurações\n\n"
                                 "O programa voltará ao estado inicial.\n\n"
                                 "Tem certeza que deseja continuar?"):
            return
        
        confirm_window = tk.Toplevel(self.root)
        confirm_window.title("Confirmar Exclusão")
        confirm_window.geometry("500x400")
        confirm_window.configure(bg=self.colors['dark_gray'])
        confirm_window.resizable(False, False)
        confirm_window.transient(self.root)
        confirm_window.grab_set()
        
        confirm_window.update_idletasks()
        x = (confirm_window.winfo_screenwidth() // 2) - (confirm_window.winfo_width() // 2)
        y = (confirm_window.winfo_screenheight() // 2) - (confirm_window.winfo_height() // 2)
        confirm_window.geometry(f"+{x}+{y}")
        
        self.apply_dark_theme(confirm_window)
        
        main_frame = tk.Frame(confirm_window, bg=self.colors['medium_gray'], padx=30, pady=30)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title_frame = tk.Frame(main_frame, bg=self.colors['medium_gray'])
        title_frame.pack(fill='x', pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="🚨 CONFIRMAÇÃO FINAL", 
                              font=('Segoe UI', 16, 'bold'),
                              fg=self.colors['danger'], bg=self.colors['medium_gray'])
        title_label.pack()
        
        warning_text = ("Para confirmar a exclusão de TODOS os dados,\n"
                       "digite sua senha mestra abaixo:")
        warning_label = tk.Label(main_frame, text=warning_text,
                               font=('Segoe UI', 11), fg=self.colors['ice_white'], 
                               bg=self.colors['medium_gray'], justify='center')
        warning_label.pack(pady=(0, 20))
        
        password_label = tk.Label(main_frame, text="Senha Mestra:", font=('Segoe UI', 12),
                                fg=self.colors['ice_white'], bg=self.colors['medium_gray'])
        password_label.pack(anchor='w', pady=(0, 5))
        
        password_entry = tk.Entry(main_frame, show="*", font=('Segoe UI', 12),
                                bg=self.colors['light_gray'], fg=self.colors['ice_white'],
                                insertbackground=self.colors['ice_white'])
        password_entry.pack(fill='x', pady=(0, 20))
        
        attempts = {'count': 0}
        max_attempts = 3
        
        def confirm_deletion():
            password = password_entry.get()
            
            if not password:
                messagebox.showerror("Erro", "Digite sua senha mestra")
                return
            
            if password != self.master_password:
                attempts['count'] += 1
                remaining = max_attempts - attempts['count']
                
                if remaining > 0:
                    messagebox.showerror("Erro", f"Senha incorreta!\n\nTentativas restantes: {remaining}")
                    password_entry.delete(0, tk.END)
                    password_entry.focus()
                else:
                    messagebox.showerror("Acesso Negado", "Muitas tentativas incorretas. Operação cancelada.")
                    confirm_window.destroy()
                return
            
            try:
                if os.path.exists(self.data_file):
                    os.remove(self.data_file)
                
                import glob
                backup_files = glob.glob("backup_passwords_*.enc")
                for backup_file in backup_files:
                    try:
                        os.remove(backup_file)
                    except:
                        pass
                
                self.master_password = None
                self.cipher_suite = None
                self.passwords = {}
                
                messagebox.showinfo("Concluído", 
                                  "Todos os dados foram apagados com sucesso!\n\n"
                                  "O programa será reiniciado.")
                
                confirm_window.destroy()
                
                self.clear_window()
                self.show_setup_screen()
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao apagar dados: {e}")
        
        button_frame = tk.Frame(main_frame, bg=self.colors['medium_gray'])
        button_frame.pack(fill='x', pady=20)
        
        cancel_btn = self.create_modern_button(button_frame, "Cancelar", 
                                             confirm_window.destroy, style='secondary')
        cancel_btn.pack(side='left', padx=(0, 10))
        
        delete_btn = self.create_modern_button(button_frame, "APAGAR TUDO", 
                                             confirm_deletion, style='danger')
        delete_btn.pack(side='right')
        
        password_entry.focus()
    
    def create_backup(self):
        import shutil
        import datetime
        
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"backup_passwords_{timestamp}.enc"
            shutil.copy2(self.data_file, backup_file)
            messagebox.showinfo("Sucesso", f"Backup criado: {backup_file}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao criar backup: {e}")
    
    def logout(self):
        if messagebox.askyesno("Confirmação", "Deseja realmente sair?"):
            self.master_password = None
            self.cipher_suite = None
            self.passwords = {}
            self.show_login_screen()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = PasswordManager()
    app.run()