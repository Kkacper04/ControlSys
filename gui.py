import threading
from pathlib import Path
from PIL import Image
import customtkinter as ctk
from customtkinter import filedialog
from sorter import SortingSystem, get_latest_model_path

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("System Kontroli Jakości")
        self.geometry("900x600")
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.sidebar_frame = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color="#1e293b")
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Panel Wizyjny", font=ctk.CTkFont(family="Inter", size=24, weight="bold"), text_color="#3b82f6")
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 40))
        
        self.start_button = ctk.CTkButton(self.sidebar_frame, text="START", command=self.start_system, fg_color="#28a745", hover_color="#218838", text_color="white", height=60, font=ctk.CTkFont(size=18, weight="bold"))
        self.start_button.grid(row=1, column=0, padx=20, pady=(15, 10), sticky="ew")
        
        self.stop_button = ctk.CTkButton(self.sidebar_frame, text="STOP", command=self.stop_system, fg_color="#dc3545", hover_color="#c82333", text_color="white", state="disabled", height=60, font=ctk.CTkFont(size=18, weight="bold"))
        self.stop_button.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        self.upload_button = ctk.CTkButton(self.sidebar_frame, text="WGRAJ ZDJĘCIE", command=self.upload_image, fg_color="#007bff", hover_color="#0056b3", text_color="white", state="disabled", height=60, font=ctk.CTkFont(size=18, weight="bold"))
        self.upload_button.grid(row=3, column=0, padx=20, pady=(30, 10), sticky="ew")

        self.model_info_label = ctk.CTkLabel(self.sidebar_frame, text="Wagi: Brak", font=ctk.CTkFont(size=11), text_color="#94a3b8", wraplength=220)
        self.model_info_label.grid(row=6, column=0, padx=20, pady=20, sticky="s")
        
        self.main_frame = ctk.CTkFrame(self, fg_color="#0f172a")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_rowconfigure(2, weight=0)
        
        self.preview_title = ctk.CTkLabel(self.main_frame, text="Podgląd Zbadanego Owocu", font=ctk.CTkFont(size=20, weight="bold"))
        self.preview_title.grid(row=0, column=0, padx=10, pady=(15, 5))
        
        self.image_frame = ctk.CTkFrame(self.main_frame, fg_color="#1e293b", corner_radius=12)
        self.image_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.image_frame.grid_rowconfigure(0, weight=1)
        self.image_frame.grid_columnconfigure(0, weight=1)
        
        self.image_label = ctk.CTkLabel(self.image_frame, text="Brak obrazu", text_color="#64748b", font=ctk.CTkFont(size=16))
        self.image_label.grid(row=0, column=0)
        
        self.result_label = ctk.CTkLabel(self.main_frame, text="- Oczekuję na dane -", font=ctk.CTkFont(size=45, weight="bold"), text_color="#94a3b8")
        self.result_label.grid(row=2, column=0, padx=20, pady=(10, 30))
        
        self.system = SortingSystem(result_callback=self.on_fruit_processed)
        
    def start_system(self):
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.upload_button.configure(state="normal")
        
        model_path = get_latest_model_path()
        self.model_info_label.configure(text=f"Aktywne wagi:\n{Path(model_path).name}")
        
        threading.Thread(target=self.system.start, daemon=True).start()

    def stop_system(self):
        self.stop_button.configure(state="disabled")
        self.start_button.configure(state="normal")
        self.upload_button.configure(state="disabled")
        self.system.stop()
        self.result_label.configure(text="- System Wyłączony -", text_color="#94a3b8")

    def on_fruit_processed(self, status, is_rotten, filepath):
        def update_gui():
            color = "#ef4444" if is_rotten else "#10b981"
            self.result_label.configure(text=status.upper(), text_color=color)
            
            try:
                img = Image.open(filepath)
                img.thumbnail((500, 500))
                ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                self.image_label.configure(image=ctk_image, text="")
                self.image_label.image = ctk_image
            except Exception as e:
                print(f"Błąd odczytu podglądu: {e}")

        self.after(0, update_gui)

    def upload_image(self):
        file_path = filedialog.askopenfilename(
            title="Wybierz zdjęcie owocu",
            filetypes=[("Obrazy", "*.png;*.jpg;*.jpeg")]
        )
        if file_path:
            threading.Thread(target=self.system.process_file, args=(Path(file_path), True), daemon=True).start()

if __name__ == "__main__":
    app = App()
    app.mainloop()
