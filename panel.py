import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import threading
import os
import time
import queue
import json
from PIL import Image, ImageTk
import pygame
from pygame import mixer
from bot import Bot

class CorsaireSlideAnimation:
    def __init__(self, parent):
        self.parent = parent
        self.canvas = None
        self.animation_active = False
        self.duration = 1500  
        self.start_x = 800   
        self.end_x = 350     
        self.y_pos = 75      
        
    def create_canvas(self):
        try:
            self.canvas = tk.Canvas(
                self.parent,
                width=700,
                height=150,
                bg='#1e1e1e',
                highlightthickness=0
            )
            self.canvas.pack(fill='both', expand=True)
            return True
        except Exception as e:
            print(f"Erreur création canvas: {e}")
            return False
    
    def draw_frame(self, x, alpha):
        try:
            if not self.canvas or not self.canvas.winfo_exists():
                return False
            
            self.canvas.delete("all")
            color = f"#{int(alpha*255):02x}ff88"  
            
            self.canvas.create_text(
                x, self.y_pos,
                text="CORSAIRE",
                font=('Arial', 48, 'bold'),
                fill=color,
                anchor='center'
            )
            
            return True
             
        except Exception as e:
            print(f"Erreur dessin: {e}")
            return False
    
    def animate(self, callback=None):
        if self.animation_active:
            return False
        
        if not self.create_canvas():
            return False
            
        self.animation_active = True
        self.start_time = time.time()
        self.callback = callback
        self.update_animation()
        return True
    
    def update_animation(self):
        if not self.animation_active:
            return
            
        elapsed = (time.time() - self.start_time) * 1000 
        progress = min(1.0, elapsed / self.duration)
        eased_progress = 1 - (1 - progress) ** 3
        current_x = self.start_x + (self.end_x - self.start_x) * eased_progress
        alpha = min(1.0, progress * 1.5)  
        
        if not self.draw_frame(current_x, alpha):
            self.animation_active = False
            return
            
        if progress < 1.0:
            self.parent.after(16, self.update_animation)
        else:
            self.animation_active = False
            if self.callback:
                self.parent.after(300, self.callback)

class CorsairePanel:
    def __init__(self):
        start_time = time.time()
        print("Début initialisation...")
        
        self.log_queue = queue.Queue()
        
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title("Corsaire Control Panel")
        self.root.configure(bg='#1e1e1e')
        print("Fenêtre Tk créée")
        
        self.bot = None
        self.bot_thread = None
        self.running = False
        self.splash_photo = None
        self.original_stdout = None
        self.slide_animation = None
        
     
        self.selected_api_mode = None
        
        self.config_file = "panel_config.json"
        self.backup_config_file = "panel_config_backup.json"
        
        self.animation_frame = 0
        self.loading_dots = 0
        
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.img_path = os.path.join(self.base_dir, "logo.png")
        self.sound_path = os.path.join(self.base_dir, "startup.mp3")
        print(f"Chemins ressources:\n- Image: {self.img_path}\n- Son: {self.sound_path}")
        
        if not os.path.exists(self.img_path):
            print("ERREUR: Fichier image manquant!")
            self.root.deiconify()
            self.show_error_message("Fichier logo.png introuvable")
            return
        
        self.setup_styles()
        
       
        self.show_api_selection()
        
        self.process_log_queue()
        
        print(f"Initialisation terminée en {time.time()-start_time:.2f}s")
    
    def show_api_selection(self):
       
        self.api_selection_window = tk.Toplevel()
        self.api_selection_window.title("Sélection du mode API")
        self.api_selection_window.geometry("500x350")
        self.api_selection_window.configure(bg=self.colors['bg'])

        
        self.center_window(self.api_selection_window, 500, 350)
        
      
        title_label = tk.Label(
            self.api_selection_window,
            text="Seulement open router marche",
            font=('Arial', 18, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['accent']
        )
        title_label.pack(pady=(20, 10))
        
        subtitle_label = tk.Label(
            self.api_selection_window,
            text="Choisissez le service d'IA pour Corsaire",
            font=('Arial', 10),
            bg=self.colors['bg'],
            fg=self.colors['fg']
        )
        subtitle_label.pack(pady=(0, 30))
        
    
        buttons_frame = tk.Frame(self.api_selection_window, bg=self.colors['bg'])
        buttons_frame.pack(pady=20)
        
    
        openrouter_frame = tk.Frame(buttons_frame, bg=self.colors['secondary'], relief='raised', bd=2)
        openrouter_frame.pack(pady=10, padx=20, fill='x')
        
        openrouter_btn = tk.Button(
            openrouter_frame,
            text="OPENROUTER\n(Venice Uncensored)",
            font=('Arial', 14, 'bold'),
            bg=self.colors['accent'],
            fg='black',
            activebackground='#00cc66',
            relief='flat',
            padx=30,
            pady=20,
            command=lambda: self.select_api_mode("openrouter")
        )
        openrouter_btn.pack(fill='x', padx=5, pady=5)
        
        openrouter_info = tk.Label(
            openrouter_frame,
            text="• Modèle Venice non censuré\n• Performances optimales\n• Nécessite clé OpenRouter",
            font=('Arial', 9),
            bg=self.colors['secondary'],
            fg=self.colors['fg'],
            justify='left'
        )
        openrouter_info.pack(pady=(0, 10))
        
       
        huggingface_frame = tk.Frame(buttons_frame, bg=self.colors['secondary'], relief='raised', bd=2)
        huggingface_frame.pack(pady=10, padx=20, fill='x')
        
        huggingface_btn = tk.Button(
            huggingface_frame,
            text="🤗 HUGGINGFACE\n(marche pas click pas dessu)",
            font=('Arial', 14, 'bold'),
            bg=self.colors['info'],
            fg='white',
            activebackground='#3366cc',
            relief='flat',
            padx=30,
            pady=20,
            command=lambda: self.select_api_mode("huggingface")
        )
        huggingface_btn.pack(fill='x', padx=5, pady=5)
        
        huggingface_info = tk.Label(
            huggingface_frame,
            text="• Modèles open source\n• Gratuit avec rate limits\n• Nécessite clé HuggingFace",
            font=('Arial', 9),
            bg=self.colors['secondary'],
            fg=self.colors['fg'],
            justify='left'
        )
        huggingface_info.pack(pady=(0, 10))
        
  
        note_label = tk.Label(
            self.api_selection_window,
            text="Vous pourrez changer le mode API plus tard dans l'interface",
            font=('Arial', 8, 'italic'),
            bg=self.colors['bg'],
            fg='#888888'
        )
        note_label.pack(pady=(10, 20))
        
     
        self.api_selection_window.protocol("WM_DELETE_WINDOW", self.on_api_selection_close)
        
    
        self.api_selection_window.grab_set()
    
    def select_api_mode(self, mode):
     
        self.selected_api_mode = mode
        print(f"Mode API sélectionné: {mode.upper()}")
        
     
        self.api_selection_window.destroy()
        
     
        self.show_loading_splash()
        threading.Thread(target=self.load_resources_background, daemon=True).start()
    
    def on_api_selection_close(self):
    
        if messagebox.askokcancel("Quitter", "Quitter sans sélectionner un mode API?"):
            self.root.destroy()
            import sys
            sys.exit(0)
    
    def setup_styles(self):
        self.colors = {
            'bg': '#1e1e1e',
            'fg': '#ffffff',
            'accent': '#00ff88',
            'danger': '#ff4444',
            'success': '#44ff44',
            'warning': '#ffaa44',
            'secondary': '#333333',
            'info': '#4488ff'
        }
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Custom.TFrame', background=self.colors['bg'])
        style.configure('Custom.TLabel', background=self.colors['bg'], foreground=self.colors['fg'])
        style.configure('Custom.TButton', background=self.colors['secondary'], foreground=self.colors['fg'])
    
    def show_loading_splash(self):
        self.splash = tk.Toplevel()
        self.splash.overrideredirect(True)
        self.splash.attributes('-topmost', True)
        self.splash.configure(bg=self.colors['bg'])
        
        self.loading_label = tk.Label(
            self.splash, 
            text="CORSAIRE LOADING", 
            font=('Arial', 18, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['accent'],
            padx=30,
            pady=30
        )
        self.loading_label.pack()
        
        self.progress_var = tk.StringVar()
        self.progress_label = tk.Label(
            self.splash,
            textvariable=self.progress_var,
            font=('Arial', 10),
            bg=self.colors['bg'],
            fg=self.colors['fg']
        )
        self.progress_label.pack()
        
        self.splash.geometry("400x150")
        self.center_window(self.splash, 400, 150)
        self.splash.update()
        
        self.animate_loading()
    
    def animate_loading(self):
        try:
            if hasattr(self, 'splash') and self.splash and self.splash.winfo_exists():
                if hasattr(self, 'loading_label') and self.loading_label.winfo_exists():
                    loading_states = [
                        "CORSAIRE LOADING",
                        "CORSAIRE LOADING.",
                        "CORSAIRE LOADING..",
                        "CORSAIRE LOADING...",
                        "ZJZH",
                        "CORSAIRE LOADING...",
                        "CORSAIRE LOADING..",
                        "CORSAIRE LOADING."
                    ]
                    
                    colors = ['#00ff88', '#44ff44', '#ffaa44', '#ff4444']
                    
                    text = loading_states[self.loading_dots % len(loading_states)]
                    color = colors[self.loading_dots % len(colors)]
                    
                    self.loading_label.config(text=text, fg=color)
                    self.loading_dots += 1
                    
                    self.splash.after(300, self.animate_loading)
        except tk.TclError:
            pass
        except Exception as e:
            print(f"Erreur animation: {e}")
    
    def load_resources_background(self):
        try:
            self.progress_var.set("Chargement de l'image...")
            self.splash.update()
            time.sleep(1.2) 
            
            img = Image.open(self.img_path)
            img = img.resize((700, 500), Image.Resampling.LANCZOS)
            self.splash_photo = ImageTk.PhotoImage(img)
            
            self.progress_var.set("Initialisation audio...")
            self.splash.update()
            time.sleep(0.8)
            
            try:
                if not pygame.mixer.get_init():
                    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=1024)
                    pygame.mixer.init()
                
                if os.path.exists(self.sound_path):
                    self.sound = pygame.mixer.Sound(self.sound_path)
                    print("Son chargé avec succès")
                else:
                    print("Fichier son introuvable")
                    self.sound = None
            except Exception as e:
                print(f"Erreur initialisation audio: {e}")
                self.sound = None
            
            self.progress_var.set("Finalisation...")
            self.splash.update()
            time.sleep(0.8)
            
            self.root.after(0, self.show_transition_animation)
            
        except Exception as e:
            print(f"ERREUR Chargement: {e}")
            self.root.after(0, lambda: self.show_error_message(str(e)))
    
    def show_transition_animation(self):
        try:
            if not (hasattr(self, 'splash') and self.splash and self.splash.winfo_exists()):
                return
                
            for widget in self.splash.winfo_children():
                widget.destroy()
            
            self.splash.geometry("700x150")
            self.center_window(self.splash, 700, 150)
            
            self.slide_animation = CorsaireSlideAnimation(self.splash)
            success = self.slide_animation.animate(
                callback=self.update_splash
            )
            
            if not success:
                self.root.after(0, self.update_splash)
                
        except Exception as e:
            print(f"Erreur animation transition: {e}")
            self.root.after(0, self.update_splash)

    def update_splash(self):
        try:
            if not (hasattr(self, 'splash') and self.splash and self.splash.winfo_exists()):
                return
                
            for widget in self.splash.winfo_children():
                widget.destroy()
            
            main_frame = tk.Frame(self.splash, bg=self.colors['bg'])
            main_frame.pack(fill='both', expand=True)
            
            image_label = tk.Label(main_frame, image=self.splash_photo, bg=self.colors['bg'])
            image_label.pack()
            
            button_frame = tk.Frame(main_frame, bg=self.colors['bg'])
            button_frame.pack(pady=10)
            
            start_button = tk.Button(
                button_frame,
                text="LANCER CORSAIRE",
                font=('Arial', 14, 'bold'),
                bg=self.colors['success'],
                fg='black',
                activebackground=self.colors['accent'],
                relief='raised',
                padx=20,
                pady=10,
                command=self.close_splash
            )
            start_button.pack()
            
          
            api_mode_text = "OpenRouter Venice" if self.selected_api_mode == "openrouter" else "HuggingFace Inference"
            api_info_label = tk.Label(
                main_frame,
                text=f"Mode API: {api_mode_text}",
                font=('Arial', 10, 'bold'),
                bg=self.colors['bg'],
                fg=self.colors['accent']
            )
            api_info_label.pack(pady=5)
            
            info_label = tk.Label(
                main_frame,
                text="Cliquez sur le bouton ou l'image pour continuer",
                font=('Arial', 10),
                bg=self.colors['bg'],
                fg=self.colors['fg']
            )
            info_label.pack(pady=5)
            
            self.splash.geometry("700x650")
            self.center_window(self.splash, 700, 650)
            
            self.splash.bind("<Button-1>", lambda e: self.close_splash())
            image_label.bind("<Button-1>", lambda e: self.close_splash())
            
        except Exception as e:
            print(f"Erreur update splash: {e}")
            self.close_splash()

    def show_error_message(self, message):
        messagebox.showerror("Erreur Corsaire", message)

    def center_window(self, window, width, height):
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        window.geometry(f"{width}x{height}+{x}+{y}")

    def close_splash(self):
        if hasattr(self, 'sound') and self.sound:
            try:
                pygame.mixer.stop()
                self.sound.play()
                print("Son joué avec succès")
                time.sleep(0.2)
            except Exception as e:
                print(f"ERREUR Son: {e}")
        
        if hasattr(self, 'splash') and self.splash:
            self.splash.destroy()
        self.initialize_main_ui()
        self.root.deiconify()

    def initialize_main_ui(self):
        self.root.geometry("950x750")
        self.center_window(self.root, 950, 750)
        self.setup_ui()
        self.load_config()
        self.load_ids()
        mode_name = "OpenRouter Venice" if self.selected_api_mode == "openrouter" else "HuggingFace Inference"
        self.log(f"Panel Corsaire initialisé avec {mode_name}. Prêt à fonctionner.")

    def setup_ui(self):
        self.root.configure(bg=self.colors['bg'])
        
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
      
        api_mode_text = "OpenRouter" if self.selected_api_mode == "openrouter" else "HuggingFace"
        title_label = tk.Label(
            main_frame,
            text=f"PHEBIUS PANEL - CORSAIRE BOT v2.1 ({api_mode_text})",
            font=('Arial', 18, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['accent']
        )
        title_label.pack(pady=(0, 20))
        
        config_frame = tk.LabelFrame(
            main_frame,
            text="Configuration",
            font=('Arial', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['fg'],
            relief='ridge',
            bd=2
        )
        config_frame.pack(fill='x', pady=(0, 15))
        
        for i in range(4):
            config_frame.grid_columnconfigure(1, weight=1)
        
        entry_style = {
            'font': ('Arial', 11),
            'bg': self.colors['secondary'],
            'fg': self.colors['fg'],
            'insertbackground': self.colors['accent'],
            'relief': 'flat',
            'bd': 1
        }
        
        self.token_entry = tk.Entry(config_frame, width=50, show="*", **entry_style)
        self.channel_entry = tk.Entry(config_frame, width=50, **entry_style)
        self.master_entry = tk.Entry(config_frame, width=50, **entry_style)
        self.focus_entry = tk.Entry(config_frame, width=50, **entry_style)
        
        fields = [
            ("Token Discord:", self.token_entry),
            ("ID Salon:", self.channel_entry),
            ("ID Maître:", self.master_entry),
            ("ID Cible:", self.focus_entry)
        ]
        
        for i, (text, entry) in enumerate(fields):
            label = tk.Label(
                config_frame,
                text=text,
                font=('Arial', 11, 'bold'),
                bg=self.colors['bg'],
                fg=self.colors['fg']
            )
            label.grid(row=i, column=0, sticky='e', padx=(10, 5), pady=8)
            entry.grid(row=i, column=1, sticky='ew', padx=(5, 10), pady=8)
        
        control_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        control_frame.pack(fill='x', pady=(0, 15))
        
        btn_frame1 = tk.Frame(control_frame, bg=self.colors['bg'])
        btn_frame1.pack(side='top', fill='x', pady=(0, 5))
        
        left_btn_frame = tk.Frame(btn_frame1, bg=self.colors['bg'])
        left_btn_frame.pack(side='left')
        
        self.start_btn = tk.Button(
            left_btn_frame,
            text="DÉMARRER",
            command=self.start_bot,
            font=('Arial', 12, 'bold'),
            bg=self.colors['success'],
            fg='black',
            activebackground=self.colors['accent'],
            relief='raised',
            padx=20,
            pady=8
        )
        self.start_btn.pack(side='left', padx=(0, 10))
        
        self.stop_btn = tk.Button(
            left_btn_frame,
            text="ARRÊTER",
            command=self.stop_bot,
            font=('Arial', 12, 'bold'),
            bg=self.colors['danger'],
            fg='white',
            activebackground='#cc0000',
            relief='raised',
            padx=20,
            pady=8,
            state='disabled'
        )
        self.stop_btn.pack(side='left', padx=(0, 10))
        
        self.api_switch_btn = tk.Button(
            left_btn_frame,
            text="CHANGER API",
            command=self.change_api_mode,
            font=('Arial', 10),
            bg=self.colors['warning'],
            fg='black',
            relief='raised',
            padx=15,
            pady=8
        )
        self.api_switch_btn.pack(side='left')
        
        status_frame = tk.Frame(btn_frame1, bg=self.colors['bg'])
        status_frame.pack(side='right')
        
        self.status_label = tk.Label(
            status_frame,
            text="ARRÊTÉ",
            font=('Arial', 12, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['danger']
        )
        self.status_label.pack()
        
        btn_frame2 = tk.Frame(control_frame, bg=self.colors['bg'])
        btn_frame2.pack(side='top', fill='x')
        
        mgmt_btn_frame = tk.Frame(btn_frame2, bg=self.colors['bg'])
        mgmt_btn_frame.pack(side='left')
        
        save_btn = tk.Button(
            mgmt_btn_frame,
            text="SAUVEGARDER",
            command=self.save_config,
            font=('Arial', 10),
            bg=self.colors['warning'],
            fg='black',
            relief='raised',
            padx=15,
            pady=6
        )
        save_btn.pack(side='left', padx=(0, 10))
        
        load_btn = tk.Button(
            mgmt_btn_frame,
            text="CHARGER",
            command=self.load_config_dialog,
            font=('Arial', 10),
            bg=self.colors['info'],
            fg='white',
            relief='raised',
            padx=15,
            pady=6
        )
        load_btn.pack(side='left', padx=(0, 10))
        
        backup_btn = tk.Button(
            mgmt_btn_frame,
            text="BACKUP",
            command=self.create_backup,
            font=('Arial', 10),
            bg=self.colors['secondary'],
            fg='white',
            relief='raised',
            padx=15,
            pady=6
        )
        backup_btn.pack(side='left', padx=(0, 10))
        
        clear_btn = tk.Button(
            mgmt_btn_frame,
            text="NETTOYER",
            command=self.clear_logs,
            font=('Arial', 10),
            bg=self.colors['secondary'],
            fg='white',
            relief='raised',
            padx=15,
            pady=6
        )
        clear_btn.pack(side='left')
        
        info_frame = tk.Frame(btn_frame2, bg=self.colors['bg'])
        info_frame.pack(side='right')
        
        self.save_info_label = tk.Label(
            info_frame,
            text="",
            font=('Arial', 9),
            bg=self.colors['bg'],
            fg=self.colors['fg']
        )
        self.save_info_label.pack()
        
        log_frame = tk.LabelFrame(
            main_frame,
            text="Logs du système",
            font=('Arial', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['fg'],
            relief='ridge',
            bd=2
        )
        log_frame.pack(fill='both', expand=True)
        
        self.log_area = scrolledtext.ScrolledText(
            log_frame,
            height=20,
            font=('Consolas', 10),
            bg='#000000',
            fg=self.colors['accent'],
            insertbackground=self.colors['accent'],
            selectbackground=self.colors['secondary'],
            relief='flat',
            bd=5
        )
        self.log_area.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.update_save_info()

    def change_api_mode(self):
       
        if self.running:
            messagebox.showwarning("Attention", "Arrêtez le bot avant de changer de mode API!")
            return
        
   
        dialog = tk.Toplevel(self.root)
        dialog.title("Changer le mode API")
        dialog.geometry("400x250")
        dialog.configure(bg=self.colors['bg'])
        dialog.resizable(False, False)
        self.center_window(dialog, 400, 250)
        dialog.grab_set()
        
        title = tk.Label(
            dialog,
            text="Sélectionner le nouveau mode API",
            font=('Arial', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['accent']
        )
        title.pack(pady=20)
        
        current_mode = "OpenRouter" if self.selected_api_mode == "openrouter" else "HuggingFace"
        current_label = tk.Label(
            dialog,
            text=f"Mode actuel: {current_mode}",
            font=('Arial', 10),
            bg=self.colors['bg'],
            fg=self.colors['fg']
        )
        current_label.pack(pady=10)
        
        def switch_to_openrouter():
            self.selected_api_mode = "openrouter"
            self.log("Mode API changé vers OpenRouter Venice", "SUCCESS")
            messagebox.showinfo("Mode API", "Mode changé vers OpenRouter Venice")
            dialog.destroy()
            self.refresh_title()
        
        def switch_to_huggingface():
            self.selected_api_mode = "huggingface"
            self.log("Mode API changé vers HuggingFace", "SUCCESS")
            messagebox.showinfo("Mode API", "Mode changé vers HuggingFace Inference")
            dialog.destroy()
            self.refresh_title()
        
        openrouter_btn = tk.Button(
            dialog,
            text="OpenRouter Venice",
            command=switch_to_openrouter,
            font=('Arial', 12, 'bold'),
            bg=self.colors['accent'],
            fg='black',
            padx=20,
            pady=10
        )
        openrouter_btn.pack(pady=5)
        
        huggingface_btn = tk.Button(
            dialog,
            text="HuggingFace Inference",
            command=switch_to_huggingface,
            font=('Arial', 12, 'bold'),
            bg=self.colors['info'],
            fg='white',
            padx=20,
            pady=10
        )
        huggingface_btn.pack(pady=5)
    
    def refresh_title(self):
        """Rafraîchit le titre avec le nouveau mode API"""
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Label) and "PHEBIUS PANEL" in child.cget("text"):
                        api_mode_text = "OpenRouter" if self.selected_api_mode == "openrouter" else "HuggingFace"
                        child.config(text=f"PHEBIUS PANEL - CORSAIRE BOT v2.1 ({api_mode_text})")
                        break

    def get_default_config(self):
        return {
            'token': os.getenv('DISCORD_TOKEN', ''),
            'channel_id': '1399039980738707462',
            'master_id': '////',
            'focus_id': '995302125494075462',
            'saved_at': time.strftime("%Y-%m-%d %H:%M:%S"),
            'version': '2.1'
        }

    def load_config(self):
        try:
            config_loaded = False
            
            if os.path.exists(self.config_file):
                try:
                    with open(self.config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                    config_loaded = True
                    self.log("Configuration chargée depuis le fichier principal")
                except Exception as e:
                    self.log(f"Erreur fichier principal: {e}", "WARNING")
            
            if not config_loaded and os.path.exists(self.backup_config_file):
                try:
                    with open(self.backup_config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                    config_loaded = True
                    self.log("Configuration restaurée depuis le backup", "WARNING")
                except Exception as e:
                    self.log(f"Erreur backup: {e}", "ERROR")
            
            if not config_loaded:
                config = self.get_default_config()
                self.log("Configuration par défaut utilisée")
            
            self.apply_config(config)
            self.update_save_info()
            
        except Exception as e:
            self.log(f"Erreur critique chargement config: {e}", "ERROR")
            self.apply_config(self.get_default_config())

    def apply_config(self, config):
        try:
            for entry in [self.token_entry, self.channel_entry, self.master_entry, self.focus_entry]:
                entry.delete(0, 'end')

            self.token_entry.insert(0, config.get('token', ''))
            self.channel_entry.insert(0, config.get('channel_id', ''))
            self.master_entry.insert(0, config.get('master_id', ''))
            self.focus_entry.insert(0, config.get('focus_id', ''))
            
        except Exception as e:
            self.log(f"Erreur application config: {e}", "ERROR")

    def save_config(self):
        try:
            config = {
                'token': self.token_entry.get(),
                'channel_id': self.channel_entry.get(),
                'master_id': self.master_entry.get(),
                'focus_id': self.focus_entry.get(),
                'saved_at': time.strftime("%Y-%m-%d %H:%M:%S"),
                'version': '2.1'
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            with open(self.backup_config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.log("Configuration sauvegardée avec succès", "SUCCESS")
            self.update_save_info()
            messagebox.showinfo("Sauvegarde", "Configuration sauvegardée avec succès!\nBackup automatique créé.")
            
        except Exception as e:
            self.log(f"Erreur sauvegarde config: {e}", "ERROR")
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {e}")

    def load_config_dialog(self):
        if self.running:
            messagebox.showwarning("Attention", "Arrêtez le bot avant de charger une nouvelle configuration!")
            return
        
        if messagebox.askyesno("Charger configuration", "Voulez-vous recharger la configuration sauvegardée?\nCela remplacera les valeurs actuelles."):
            self.load_config()

    def create_backup(self):
        try:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            backup_file = f"panel_config_backup_{timestamp}.json"
            
            config = {
                'token': self.token_entry.get(),
                'channel_id': self.channel_entry.get(),
                'master_id': self.master_entry.get(),
                'focus_id': self.focus_entry.get(),
                'saved_at': time.strftime("%Y-%m-%d %H:%M:%S"),
                'version': '2.1',
                'backup_type': 'manual'
            }
            
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.log(f"Backup manuel créé: {backup_file}", "SUCCESS")
            messagebox.showinfo("Backup", f"Backup créé avec succès!\nFichier: {backup_file}")
            
        except Exception as e:
            self.log(f"Erreur création backup: {e}", "ERROR")
            messagebox.showerror("Erreur", f"Erreur création backup: {e}")

    def update_save_info(self):
        try:
            if os.path.exists(self.config_file):
                mod_time = os.path.getmtime(self.config_file)
                formatted_time = time.strftime("%d/%m %H:%M", time.localtime(mod_time))
                self.save_info_label.config(text=f"Dernière sauvegarde: {formatted_time}")
            else:
                self.save_info_label.config(text="Aucune sauvegarde")
        except Exception:
            self.save_info_label.config(text="Info indisponible")

    def load_ids(self):
        try:
            if not self.channel_entry.get():
                temp_bot = Bot(api_mode=self.selected_api_mode)
                self.channel_entry.insert(0, temp_bot.CHANNEL_ID)
                self.master_entry.insert(0, temp_bot.MASTER_ID)
                self.focus_entry.insert(0, temp_bot.FOCUS_ID)
                self.log(f"IDs chargés depuis le bot: Salon={temp_bot.CHANNEL_ID}")
        except Exception as e:
            self.log(f"Erreur chargement IDs: {e}")

    def log(self, message, level="INFO"):
        timestamp = time.strftime("%H:%M:%S")
        
        prefix_map = {
            "INFO": "[INFO]",
            "SUCCESS": "[SUCCESS]",
            "ERROR": "[ERROR]",
            "WARNING": "[WARNING]",
            "BOT": "[BOT]",
            "DEBUG": "[DEBUG]"
        }
        
        prefix = prefix_map.get(level, "[LOG]")
        formatted_message = f"[{timestamp}] {prefix} {message}"
        
        self.log_queue.put(formatted_message)

    def process_log_queue(self):
        try:
            while True:
                message = self.log_queue.get_nowait()
                self.log_area.config(state='normal')
                self.log_area.insert('end', message + '\n')
                self.log_area.config(state='disabled')
                self.log_area.see('end')
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.process_log_queue)

    def clear_logs(self):
        self.log_area.config(state='normal')
        self.log_area.delete(1.0, 'end')
        self.log_area.config(state='disabled')
        self.log("Logs nettoyés", "INFO")

    def bot_logger(self, message):
        if "ERROR" in message.upper() or "ERREUR" in message.upper():
            self.log(message, "ERROR")
        elif any(word in message.upper() for word in ["SUCCESS", "SUCCÈS", "DÉMARR", "✓"]):
            self.log(message, "SUCCESS")
        elif "WARNING" in message.upper() or "ATTENTION" in message.upper() or "⚠️" in message:
            self.log(message, "WARNING")
        elif "DEBUG" in message.upper():
            self.log(message, "DEBUG")
        else:
            self.log(message, "BOT")

    def start_bot(self):
        if self.running:
            self.log("Le bot est déjà en marche!", "WARNING")
            return
        
        try:
            token = self.token_entry.get().strip()
            if not token:
                self.log("❌ Token Discord requis!", "ERROR")
                messagebox.showerror("Erreur", "Token Discord requis!")
                return
            
            channel_id = self.channel_entry.get().strip()
            if not channel_id or not channel_id.isdigit():
                self.log("❌ ID du salon requis (chiffres uniquement)!", "ERROR")
                messagebox.showerror("Erreur", "ID du salon requis (chiffres uniquement)!")
                return
            
            master_id = self.master_entry.get().strip()
            if not master_id or not master_id.isdigit():
                self.log("❌ ID du maître requis (chiffres uniquement)!", "ERROR")
                messagebox.showerror("Erreur", "ID du maître requis (chiffres uniquement)!")
                return
            
            focus_id = self.focus_entry.get().strip()
            if not focus_id or not focus_id.isdigit():
                self.log("❌ ID de la cible requis (chiffres uniquement)!", "ERROR")
                messagebox.showerror("Erreur", "ID de la cible requis (chiffres uniquement)!")
                return
            
            self.log("Initialisation de Corsaire...", "INFO")
            
         
            self.bot = Bot(api_mode=self.selected_api_mode)
            
            self.bot.update_config_from_panel(token, channel_id, master_id, focus_id)
            
            api_mode_name = "OpenRouter Venice" if self.selected_api_mode == "openrouter" else "HuggingFace Inference"
            self.log(f"Configuration appliquée avec {api_mode_name}:", "INFO")
            self.log(f"   • Canal: {channel_id}", "INFO")
            self.log(f"   • Maître: {master_id}", "INFO") 
            self.log(f"   • Cible: {focus_id}", "INFO")
            
            self.redirect_bot_output()
            
            self.log("Test de connexion Discord...", "INFO")
            test_success, test_message = self.bot.test_connection()
            
            if not test_success:
                self.log(f" Échec du test de connexion: {test_message}", "ERROR")
                messagebox.showerror("Erreur de connexion", f"Impossible de se connecter à Discord!\n\nErreur: {test_message}\n\nVérifiez:\n• Le token Discord\n• L'ID du salon\n• Les permissions du bot")
                return
            
            self.log("Test de connexion réussi!", "SUCCESS")
            
            self.log("Démarrage du bot...", "SUCCESS")
            
            start_success = self.bot.start_async()
            
            if start_success:
                self.running = True
                self.start_btn.config(state='disabled')
                self.stop_btn.config(state='normal')
                self.api_switch_btn.config(state='disabled')
                self.status_label.config(text="✅ ACTIF", fg=self.colors['success'])
                
                self.log("t'a démarer l'engin enfin.", "SUCCESS")
                self.log(" Bot en surveillance du salon...", "SUCCESS")
                self.log(" Prêt à répondre aux messages", "SUCCESS")
                
                self.monitor_bot()
                self.save_config()
                
            else:
                raise Exception("Échec du démarrage asynchrone du bot")
            
        except Exception as e:
            self.log(f"❌ ERREUR CRITIQUE DE DÉMARRAGE: {str(e)}", "ERROR")
            messagebox.showerror("Erreur Critique", f"Erreur de démarrage du bot:\n\n{str(e)}\n\nVérifiez la configuration et réessayez.")
            
            self.start_btn.config(state='normal')
            self.stop_btn.config(state='disabled')
            self.api_switch_btn.config(state='normal')
            self.status_label.config(text="❌ ERREUR", fg=self.colors['danger'])
            self.running = False
            
            if self.bot:
                try:
                    self.bot.stop()
                except:
                    pass
                self.bot = None

    def monitor_bot(self):
        if self.running and self.bot:
            if not self.bot.is_running():
                self.log("⚠️ Bot arrêté automatiquement (connexion perdue ou erreur)", "WARNING")
                self.running = False
                self.update_ui_after_stop()
                return
            
            self.status_label.config(text="✅ ACTIF", fg=self.colors['success'])
            self.root.after(3000, self.monitor_bot)
        else:
            self.update_ui_after_stop()

    def redirect_bot_output(self):
        import sys
        import io
        
        class LogRedirector(io.StringIO):
            def __init__(self, logger):
                super().__init__()
                self.logger = logger
            
            def write(self, message):
                if message.strip():
                    self.logger(message.strip())
                return len(message)
            
            def flush(self):
                pass
        
        if not hasattr(self, 'original_stdout') or not self.original_stdout:
            self.original_stdout = sys.stdout
        
        sys.stdout = LogRedirector(self.bot_logger)

    def stop_bot(self):
        if not self.running:
            self.log(" Le bot n'est pas en marche", "WARNING")
            return
    
        self.log(" Arrêt de Corsaire demandé...", "INFO")
        self.stop_btn.config(state='disabled', text="ARRÊT EN COURS...")
        self.status_label.config(text="⏸️ ARRÊT...", fg=self.colors['warning'])

        try:
            if self.bot:
                self.log("📤 Envoi signal d'arrêt au bot...", "DEBUG")
                self.bot.stop()
                self.root.after(2000, self.finalize_stop)
            else:
                self.finalize_stop()
            
        except Exception as e:
            self.log(f" Erreur lors de l'arrêt: {e}", "ERROR")
            self.finalize_stop()

    def finalize_stop(self):
        try:
            if hasattr(self, 'original_stdout') and self.original_stdout:
                import sys
                sys.stdout = self.original_stdout
                self.log(" Sortie standard restaurée", "DEBUG")
            
            self.running = False
            self.bot = None
            
            self.log(" t'a enfin arrêté l'bot", "SUCCESS")
            
        except Exception as e:
            self.log(f" Erreur finalisation arrêt: {e}", "WARNING")
        finally:
            self.update_ui_after_stop()

    def update_ui_after_stop(self):
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled', text="ARRÊTER")
        self.api_switch_btn.config(state='normal')
        self.status_label.config(text="ARRÊTÉ", fg=self.colors['danger'])
        self.running = False

    def run(self):
        try:
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            self.root.mainloop()
        except Exception as e:
            print(f"ERREUR MAINLOOP: {e}")

    def on_closing(self):
        if self.running:
            if messagebox.askokcancel("Quitter", "Le bot est encore actif. T'veux vrm quitté??\nLe bot sera arrêté automatiquement."):
                self.log("Fermeture de l'application demandée", "INFO")
                if self.bot:
                    self.bot.stop()
                time.sleep(1) 
                self.root.destroy()
        else:
            self.root.destroy()

if __name__ == "__main__":
    try:
        print("Démarrage du Panel Corsaire...")
        panel = CorsairePanel()
        panel.run()
    except Exception as e:
        print(f"ERREUR CRITIQUE PANEL: {e}")
        input("Appuyez sur Entrée pour quitter...")