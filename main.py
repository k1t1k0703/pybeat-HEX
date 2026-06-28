import os
import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser

class PybeatEngineerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("pybeat HEX v5.101")
        self.root.geometry("650x550")
        
        style = ttk.Style()
        style.theme_use('clam')
        
        self.init_interface()

    def init_interface(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.tab_main = ttk.Frame(self.notebook)
        self.tab_logs = ttk.Frame(self.notebook)
        self.tab_about = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_main, text=" Конфигурация ")
        self.notebook.add(self.tab_logs, text=" Логи ")
        self.notebook.add(self.tab_about, text=" Про pybeat ")

        # Панель параметров
        frame = ttk.LabelFrame(self.tab_main, text=" Параметры потока ", padding=15)
        frame.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame, text="Ввод:").grid(row=0, column=0, sticky="w")
        self.ent_in = ttk.Entry(frame, width=50)
        self.ent_in.grid(row=0, column=1, padx=5, pady=2)
        ttk.Button(frame, text="Обзор...", command=self.browse_in).grid(row=0, column=2)

        ttk.Label(frame, text="Вывод:").grid(row=1, column=0, sticky="w")
        self.ent_out = ttk.Entry(frame, width=50)
        self.ent_out.grid(row=1, column=1, padx=5, pady=2)
        self.ent_out.insert(0, "output.js")

        ttk.Label(frame, text="Режим обработки:").grid(row=2, column=0, sticky="w", pady=10)
        self.cb_fmt = ttk.Combobox(frame, values=["Signed 8-bit", "Unsigned 8-bit"], width=20, state="readonly")
        self.cb_fmt.current(0)
        self.cb_fmt.grid(row=2, column=1, sticky="w", padx=5)

        ttk.Button(self.tab_main, text="Компиляция", command=self.run_worker).pack(pady=20, fill="x", padx=10)

        # Терминал
        self.log_area = tk.Text(self.tab_logs, bg="#fcfcfc", font=("Consolas", 9))
        self.log_area.pack(fill="both", expand=True)
        
        # Вкладка "Про pybeat"
        title = ttk.Label(self.tab_about, text="pybeat HEX", font=("Segoe UI", 18, "bold"))
        title.pack(pady=(20, 10))

        info = ttk.Label(self.tab_about, text=(
            "pybeat HEX — инструмент для преобразования бинарных\n"
            "файлов в JavaScript-код для bytebeat.\n\n"
            "Программа предназначена для быстрого создания\n"
            "HEX-представления аудиоданных."
        ), justify="center")
        info.pack(padx=20)

        ttk.Button(self.tab_about, text="Узнать подробнее", 
                   command=lambda: webbrowser.open("https://k1t1k.nekoweb.org/pybeat/about.html")).pack(pady=20)

    def log(self, msg):
        self.log_area.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")
        self.log_area.see("end")

    def browse_in(self):
        path = filedialog.askopenfilename()
        if path:
            self.ent_in.delete(0, "end")
            self.ent_in.insert(0, path)

    def get_js_template(self, data):
        # Превращаем байты в массив чисел для JS (это гораздо быстрее для Bytebeat)
        arr_str = ",".join(map(str, data))
        return f"((arr) => arr[t % arr.length])([{arr_str}])"

    def run_worker(self):
        threading.Thread(target=self.process, daemon=True).start()

    def process(self):
        try:
            path = self.ent_in.get()
            if not os.path.exists(path):
                raise FileNotFoundError("Файл не найден!")
                
            with open(path, "rb") as f: data = f.read()
            self.log(f"Загружено {len(data)} байт.")
            
            # Простая логика обработки перед генерацией
            js_code = self.get_js_template(data)
            
            with open(self.ent_out.get(), "w") as f: f.write(js_code)
            self.log("Код успешно сгенерирован.")
            messagebox.showinfo("Готово", "Результат записан в файл")
        except Exception as e:
            self.log(f"Ошибка: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PybeatEngineerApp(root)
    root.mainloop()