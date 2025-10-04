import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import psutil
from PIL import Image, ImageTk
import platform
import subprocess
import numpy as np

class ProTaskManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Administrador de Tareas - UMG")
        self.root.geometry("1400x800")
        self.root.configure(bg="#1f1f2e")

        # ===== Crédito =====
        credit_label = tk.Label(root, text="Desarrollado por Carlos Enrique Tobar Franco",
                                font=("Segoe UI", 10, "italic"), bg="#1f1f2e", fg="white")
        credit_label.pack(side="top", fill="x", pady=(5,0))

        # ===== Cabecera =====
        header_frame = tk.Frame(root, bg="#1f1f2e")
        header_frame.pack(fill="x", padx=10, pady=5)
        self.admin_label = tk.Label(header_frame, text="Administrador UMG",
                                    font=("Segoe UI", 12, "bold"), bg="#1f1f2e", fg="white")
        self.admin_label.pack(side="right", padx=10)

        # ===== Notebook =====
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # ===== Pestañas =====
        self.dashboard_tab = tk.Frame(self.notebook, bg="#1f1f2e")
        self.process_tab = tk.Frame(self.notebook, bg="#1f1f2e")
        self.performance_tab = tk.Frame(self.notebook, bg="#1f1f2e")
        self.history_tab = tk.Frame(self.notebook, bg="#1f1f2e")
        self.startup_tab = tk.Frame(self.notebook, bg="#1f1f2e")
        self.users_tab = tk.Frame(self.notebook, bg="#1f1f2e")
        self.details_tab = tk.Frame(self.notebook, bg="#1f1f2e")
        self.services_tab = tk.Frame(self.notebook, bg="#1f1f2e")

        self.notebook.add(self.dashboard_tab, text="Dashboard")
        self.notebook.add(self.process_tab, text="Procesos")
        self.notebook.add(self.performance_tab, text="Rendimiento")
        self.notebook.add(self.history_tab, text="Historial Apps")
        self.notebook.add(self.startup_tab, text="Apps Arranque")
        self.notebook.add(self.users_tab, text="Usuarios")
        self.notebook.add(self.details_tab, text="Detalles")
        self.notebook.add(self.services_tab, text="Servicios")

        # Variables
        self.process_history = set()
        self._after_ids = {}
        self.perf_data = {"cpu":[], "ram":[], "disk":[]}

        # Configurar pestañas
        self.setup_dashboard()
        self.setup_performance_tab()
        self.setup_process_tab()
        self.setup_history_tab()
        self.setup_startup_tab()
        self.setup_users_tab()
        self.setup_details_tab()
        self.setup_services_tab()

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # ===== DASHBOARD con botón para cargar imagen =====
    def setup_dashboard(self):
        main_frame = tk.Frame(self.dashboard_tab, bg="#1f1f2e")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Banner imagen
        self.img_frame = tk.Frame(main_frame, bg="#2e2e3e", bd=2, relief="groove")
        self.img_frame.pack(side="left", fill="y", padx=10, pady=10)
        self.img_label = tk.Label(self.img_frame, text="No hay imagen", bg="#2e2e3e")
        self.img_label.pack(padx=10, pady=10)

        # Botón para cargar imagen
        self.load_img_button = tk.Button(self.img_frame, text="Cargar imagen", 
                                         command=self.load_image_button, bg="#4a90e2", fg="white", font=("Segoe UI",10,"bold"))
        self.load_img_button.pack(pady=5)

        # Stats Cards
        stats_frame = tk.Frame(main_frame, bg="#1f1f2e")
        stats_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.cpu_card = self.create_card(stats_frame, "CPU", "#00c896")
        self.ram_card = self.create_card(stats_frame, "RAM", "#ffcc00")
        self.disk_card = self.create_card(stats_frame, "Disco", "#ff6b6b")

        self.update_dashboard()

    def load_image_button(self):
        file_path = filedialog.askopenfilename(
            title="Selecciona una imagen",
            filetypes=(("PNG files","*.png"),("JPEG files","*.jpg;*.jpeg"),("All files","*.*"))
        )
        if file_path:
            try:
                img = Image.open(file_path)
                img.thumbnail((400,400), Image.Resampling.LANCZOS)
                self.img = ImageTk.PhotoImage(img)
                self.img_label.config(image=self.img, text="")
            except Exception as e:
                self.img_label.config(text=f"No se pudo cargar la imagen:\n{e}", image="")

    # ===== Funciones para las tarjetas =====
    def create_card(self, parent, title, color):
        card = tk.Frame(parent, bg="#2e2e3e", bd=2, relief="ridge", padx=10, pady=10)
        card.pack(fill="x", pady=10)
        tk.Label(card, text=title, font=("Segoe UI", 14, "bold"), bg="#2e2e3e", fg=color).pack(anchor="w")
        label_value = tk.Label(card, text="0%", font=("Segoe UI", 20, "bold"), bg="#2e2e3e", fg="white")
        label_value.pack(anchor="center")
        canvas = tk.Canvas(card, width=150, height=150, bg="#2e2e3e", highlightthickness=0)
        canvas.pack()
        return {"frame": card, "label": label_value, "canvas": canvas, "color": color}

    # ===== Actualización Dashboard =====
    def update_dashboard(self):
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage('/').percent

        for card, value in zip([self.cpu_card, self.ram_card, self.disk_card], [cpu, ram, disk]):
            card["label"].config(text=f"{value}%")
            self.draw_donut(card["canvas"], value, card["color"])

        self._after_ids["dashboard"] = self.root.after(1000, self.update_dashboard)

    def draw_donut(self, canvas, percent, color):
        canvas.delete("all")
        w, h = int(canvas["width"]), int(canvas["height"])
        canvas.create_oval(10, 10, w-10, h-10, outline="#444", width=20)
        canvas.create_arc(10, 10, w-10, h-10, start=-90, extent=percent*3.6,
                          style="arc", outline=color, width=20)
        canvas.create_text(w//2, h//2, text=f"{percent}%", fill="white", font=("Segoe UI", 14, "bold"))

    # ===== RENDIMIENTO =====
    def setup_performance_tab(self):
        self.perf_canvas = tk.Canvas(self.performance_tab, bg="#1f1f2e", height=400)
        self.perf_canvas.pack(fill="both", expand=True, padx=20, pady=20)
        self.animate_performance()

    def animate_performance(self):
        self.perf_canvas.delete("all")
        w = int(self.perf_canvas["width"])
        h = int(self.perf_canvas["height"])
        x = np.linspace(0, w, 500)

        cpu_val = psutil.cpu_percent() / 100
        ram_val = psutil.virtual_memory().percent / 100
        disk_val = psutil.disk_usage('/').percent / 100

        self.draw_sine_wave(x, h//4, cpu_val, "green")
        self.draw_sine_wave(x, h//2, ram_val, "yellow")
        self.draw_sine_wave(x, 3*h//4, disk_val, "red")

        self._after_ids["performance"] = self.root.after(1000, self.animate_performance)

    def draw_sine_wave(self, x, y_offset, scale, color):
        points = []
        for i, xi in enumerate(x):
            yi = y_offset + np.sin(i*0.05) * 50 * scale
            points.append((xi, yi))
        for i in range(len(points)-1):
            self.perf_canvas.create_line(points[i][0], points[i][1], points[i+1][0], points[i+1][1], fill=color, width=2)

    # ===== PROCESOS =====
    def setup_process_tab(self):
        self.process_list = tk.Listbox(self.process_tab, bg="#2e2e3e", fg="white", font=("Segoe UI",12))
        self.process_list.pack(fill="both", expand=True, padx=10, pady=10)
        self.end_button = tk.Button(self.process_tab, text="Finalizar proceso", 
                                    command=self.end_process, bg="#ff4c4c", fg="white", font=("Segoe UI",12,"bold"))
        self.end_button.pack(pady=5)
        self.update_process_list()

    def update_process_list(self):
        self.process_list.delete(0, tk.END)
        for p in psutil.process_iter(['pid','name']):
            self.process_list.insert(tk.END, f"{p.info['pid']} - {p.info['name']}")
            self.process_history.add(p.info['name'])
        self._after_ids["processes"] = self.root.after(2000, self.update_process_list)

    def end_process(self):
        selected = self.process_list.curselection()
        if not selected:
            messagebox.showwarning("Seleccionar proceso","Seleccione un proceso")
            return
        pid = int(self.process_list.get(selected[0]).split(" - ")[0])
        try:
            psutil.Process(pid).terminate()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo finalizar: {e}")

    # ===== HISTORIAL DE APPS =====
    def setup_history_tab(self):
        self.history_list = tk.Listbox(self.history_tab, bg="#2e2e3e", fg="white", font=("Segoe UI",12))
        self.history_list.pack(fill="both", expand=True, padx=10, pady=10)
        self.update_history()

    def update_history(self):
        self.history_list.delete(0, tk.END)
        for app in sorted(self.process_history):
            self.history_list.insert(tk.END, app)
        self._after_ids["history"] = self.root.after(5000, self.update_history)

    # ===== APPS DE ARRANQUE =====
    def setup_startup_tab(self):
        self.startup_list = tk.Listbox(self.startup_tab, bg="#2e2e3e", fg="white", font=("Segoe UI",12))
        self.startup_list.pack(fill="both", expand=True, padx=10, pady=10)
        if platform.system() == "Windows":
            try:
                output = subprocess.check_output('wmic startup get caption', shell=True, text=True)
                for line in output.splitlines()[1:]:
                    if line.strip():
                        self.startup_list.insert(tk.END, line.strip())
            except:
                self.startup_list.insert(tk.END, "No se pudo cargar apps de arranque")

    # ===== USUARIOS =====
    def setup_users_tab(self):
        self.users_list = tk.Listbox(self.users_tab, bg="#2e2e3e", fg="white", font=("Segoe UI",12))
        self.users_list.pack(fill="both", expand=True, padx=10, pady=10)
        self.update_users()

    def update_users(self):
        self.users_list.delete(0, tk.END)
        for u in psutil.users():
            self.users_list.insert(tk.END, f"{u.name} - {u.host} - {u.terminal}")
        self._after_ids["users"] = self.root.after(5000, self.update_users)

    # ===== DETALLES =====
    def setup_details_tab(self):
        self.details_text = tk.Text(self.details_tab, bg="#2e2e3e", fg="white", font=("Segoe UI",12))
        self.details_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.update_details()

    def update_details(self):
        self.details_text.delete(1.0, tk.END)
        info = f"Sistema: {platform.system()} {platform.release()}\n"
        info += f"Procesador: {platform.processor()}\n"
        info += f"RAM total: {round(psutil.virtual_memory().total/1e9,2)} GB\n"
        info += f"Disco total: {round(psutil.disk_usage('/').total/1e9,2)} GB\n"
        self.details_text.insert(tk.END, info)
        self._after_ids["details"] = self.root.after(10000, self.update_details)

    # ===== SERVICIOS =====
    def setup_services_tab(self):
        self.services_list = tk.Listbox(self.services_tab, bg="#2e2e3e", fg="white", font=("Segoe UI",12))
        self.services_list.pack(fill="both", expand=True, padx=10, pady=10)
        self.update_services()

    def update_services(self):
        self.services_list.delete(0, tk.END)
        if platform.system() == "Windows":
            for s in psutil.win_service_iter():
                self.services_list.insert(tk.END, f"{s.name()} - {s.status()}")
        else:
            self.services_list.insert(tk.END, "Servicios solo en Windows")
        self._after_ids["services"] = self.root.after(10000, self.update_services)

    # ===== CIERRE SEGURO =====
    def on_closing(self):
        for key in self._after_ids:
            try: self.root.after_cancel(self._after_ids[key])
            except: pass
        self.root.destroy()

# ===== BLOQUE PRINCIPAL =====
if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = ProTaskManager(root)
        root.mainloop()
    except Exception as e:
        print("Error al ejecutar la aplicación:", e)
        input("Presiona Enter para salir...")
