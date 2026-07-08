import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import keyboard
import mouse
import json
import os
from pynput import mouse as pynput_mouse

class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("AutoClicker Pro")
        self.root.geometry("450x500")
        self.root.resizable(False, False)
        
        # Файл для сохранения настроек
        self.settings_file = "autoclicker_settings.json"
        
        # Переменные с значениями по умолчанию
        self.clicking = False
        self.click_thread = None
        self.click_button = tk.StringVar(value="left")
        self.click_speed = tk.DoubleVar(value=1.0)
        self.hotkey = tk.StringVar(value="F6")
        self.activation_type = tk.StringVar(value="keyboard")
        self.mouse_btn_var = tk.StringVar(value="x")
        
        # Слушатель для pynput
        self.mouse_listener = None
        
        # Загружаем сохраненные настройки
        self.load_settings()
        
        # Стили
        self.root.configure(bg='#2b2b2b')
        
        self.setup_ui()
        
        # Привязка горячей клавиши
        self.bind_activation()
        
        # Сохраняем настройки при закрытии
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def load_settings(self):
        """Загрузка настроек из файла"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                
                # Загружаем настройки с проверкой значений
                if 'click_button' in settings:
                    self.click_button.set(settings['click_button'])
                if 'click_speed' in settings:
                    speed = settings['click_speed']
                    if 0.1 <= speed <= 100.0:
                        self.click_speed.set(speed)
                if 'hotkey' in settings:
                    self.hotkey.set(settings['hotkey'])
                if 'activation_type' in settings:
                    self.activation_type.set(settings['activation_type'])
                if 'mouse_btn' in settings:
                    self.mouse_btn_var.set(settings['mouse_btn'])
                    
                print("Настройки загружены успешно")
        except Exception as e:
            print(f"Ошибка загрузки настроек: {e}")
        
    def save_settings(self):
        """Сохранение настроек в файл"""
        try:
            settings = {
                'click_button': self.click_button.get(),
                'click_speed': self.click_speed.get(),
                'hotkey': self.hotkey.get(),
                'activation_type': self.activation_type.get(),
                'mouse_btn': self.mouse_btn_var.get()
            }
            
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=4, ensure_ascii=False)
            
            print("Настройки сохранены успешно")
            return True
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")
            return False
        
    def setup_ui(self):
        # Заголовок
        title_label = tk.Label(
            self.root, 
            text="AUTOCLICKER PRO", 
            font=("Arial", 18, "bold"),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title_label.pack(pady=10)
        
        # Фрейм для выбора типа активации
        activation_frame = tk.LabelFrame(
            self.root,
            text="Тип активации",
            font=("Arial", 10, "bold"),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        activation_frame.pack(pady=10, padx=20, fill="x")
        
        # Радиокнопки для выбора типа активации
        rb_keyboard = tk.Radiobutton(
            activation_frame,
            text="Клавиатура",
            variable=self.activation_type,
            value="keyboard",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff',
            font=("Arial", 10)
        )
        rb_keyboard.pack(side="left", padx=15, pady=5)
        
        rb_mouse = tk.Radiobutton(
            activation_frame,
            text="Боковые кнопки мыши",
            variable=self.activation_type,
            value="mouse",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff',
            font=("Arial", 10)
        )
        rb_mouse.pack(side="left", padx=15, pady=5)
        
        # Фрейм для настройки активации
        self.activation_config_frame = tk.LabelFrame(
            self.root,
            text="Настройка активации",
            font=("Arial", 10, "bold"),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        self.activation_config_frame.pack(pady=10, padx=20, fill="x")
        
        # Содержимое для клавиатурной активации
        self.keyboard_frame = tk.Frame(self.activation_config_frame, bg='#2b2b2b')
        
        self.hotkey_label = tk.Label(
            self.keyboard_frame,
            text=f"Горячая клавиша: {self.hotkey.get()}",
            bg='#2b2b2b',
            fg='#ffffff',
            font=("Arial", 10)
        )
        self.hotkey_label.pack(side="left", padx=10, pady=5)
        
        change_hotkey_btn = tk.Button(
            self.keyboard_frame,
            text="Изменить",
            command=self.change_hotkey,
            bg='#404040',
            fg='#ffffff',
            activebackground='#505050',
            activeforeground='#ffffff'
        )
        change_hotkey_btn.pack(side="right", padx=10, pady=5)
        
        # Содержимое для мышиной активации
        self.mouse_frame = tk.Frame(self.activation_config_frame, bg='#2b2b2b')
        
        tk.Label(
            self.mouse_frame,
            text="Боковая кнопка:",
            bg='#2b2b2b',
            fg='#ffffff',
            font=("Arial", 10)
        ).pack(side="left", padx=10, pady=5)
        
        rb_x1 = tk.Radiobutton(
            self.mouse_frame,
            text="Mouse 4 (назад)",
            variable=self.mouse_btn_var,
            value="x",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff'
        )
        rb_x1.pack(side="left", padx=5, pady=5)
        
        rb_x2 = tk.Radiobutton(
            self.mouse_frame,
            text="Mouse 5 (вперед)",
            variable=self.mouse_btn_var,
            value="x2",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff'
        )
        rb_x2.pack(side="left", padx=5, pady=5)
        
        # Показываем соответствующий фрейм
        if self.activation_type.get() == "keyboard":
            self.keyboard_frame.pack(fill="x")
        else:
            self.mouse_frame.pack(fill="x")
        
        # Фрейм для кнопки мыши для кликов
        button_frame = tk.LabelFrame(
            self.root,
            text="Кнопка мыши для кликов",
            font=("Arial", 10, "bold"),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        button_frame.pack(pady=10, padx=20, fill="x")
        
        # Первая строка кнопок
        buttons_row1 = tk.Frame(button_frame, bg='#2b2b2b')
        buttons_row1.pack(fill="x", pady=2)
        
        rb_left = tk.Radiobutton(
            buttons_row1,
            text="Левая",
            variable=self.click_button,
            value="left",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff'
        )
        rb_left.pack(side="left", padx=10, pady=2)
        
        rb_right = tk.Radiobutton(
            buttons_row1,
            text="Правая",
            variable=self.click_button,
            value="right",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff'
        )
        rb_right.pack(side="left", padx=10, pady=2)
        
        rb_middle = tk.Radiobutton(
            buttons_row1,
            text="Средняя",
            variable=self.click_button,
            value="middle",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff'
        )
        rb_middle.pack(side="left", padx=10, pady=2)
        
        # Вторая строка кнопок (боковые)
        buttons_row2 = tk.Frame(button_frame, bg='#2b2b2b')
        buttons_row2.pack(fill="x", pady=2)
        
        rb_x1_click = tk.Radiobutton(
            buttons_row2,
            text="Mouse 4 (назад)",
            variable=self.click_button,
            value="x",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff'
        )
        rb_x1_click.pack(side="left", padx=10, pady=2)
        
        rb_x2_click = tk.Radiobutton(
            buttons_row2,
            text="Mouse 5 (вперед)",
            variable=self.click_button,
            value="x2",
            command=self.on_setting_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            selectcolor='#404040',
            activebackground='#2b2b2b',
            activeforeground='#ffffff'
        )
        rb_x2_click.pack(side="left", padx=10, pady=2)
        
        # Фрейм для скорости
        speed_frame = tk.LabelFrame(
            self.root,
            text="Скорость кликов",
            font=("Arial", 10, "bold"),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        speed_frame.pack(pady=10, padx=20, fill="x")
        
        # Ползунок для скорости
        self.speed_scale = tk.Scale(
            speed_frame,
            from_=0.1,
            to=100.0,
            resolution=0.1,
            orient="horizontal",
            variable=self.click_speed,
            command=self.on_speed_changed,
            bg='#2b2b2b',
            fg='#ffffff',
            troughcolor='#404040',
            highlightthickness=0,
            length=300
        )
        self.speed_scale.pack(pady=5, padx=10)
        
        # Метка скорости
        self.speed_label = tk.Label(
            speed_frame,
            text=f"Кликов в секунду: {self.click_speed.get():.1f}",
            bg='#2b2b2b',
            fg='#ffffff',
            font=("Arial", 10)
        )
        self.speed_label.pack(pady=5)
        
        # Кнопки управления настройками
        settings_btn_frame = tk.Frame(self.root, bg='#2b2b2b')
        settings_btn_frame.pack(pady=10)
        
        # Кнопка сохранения настроек
        save_btn = tk.Button(
            settings_btn_frame,
            text="💾 Сохранить настройки",
            command=self.save_settings_manual,
            bg='#2196F3',
            fg='#ffffff',
            activebackground='#1976D2',
            activeforeground='#ffffff',
            font=("Arial", 10),
            width=18
        )
        save_btn.pack(side="left", padx=5)
        
        # Кнопка сброса настроек
        reset_btn = tk.Button(
            settings_btn_frame,
            text="🔄 Сбросить настройки",
            command=self.reset_settings,
            bg='#FF9800',
            fg='#ffffff',
            activebackground='#F57C00',
            activeforeground='#ffffff',
            font=("Arial", 10),
            width=18
        )
        reset_btn.pack(side="left", padx=5)
        
        # Кнопка старт/стоп
        self.start_stop_btn = tk.Button(
            self.root,
            text=self.get_start_button_text(),
            command=self.toggle_clicking,
            font=("Arial", 12, "bold"),
            bg='#4CAF50',
            fg='#ffffff',
            activebackground='#45a049',
            activeforeground='#ffffff',
            width=20,
            height=2
        )
        self.start_stop_btn.pack(pady=10)
        
        # Статус
        self.status_label = tk.Label(
            self.root,
            text="Статус: Остановлен",
            bg='#2b2b2b',
            fg='#ff6b6b',
            font=("Arial", 10, "bold")
        )
        self.status_label.pack(pady=5)
        
        # Статус сохранения
        self.save_status_label = tk.Label(
            self.root,
            text="",
            bg='#2b2b2b',
            fg='#888888',
            font=("Arial", 8)
        )
        self.save_status_label.pack(pady=2)
        
        # Инструкция
        info_label = tk.Label(
            self.root,
            text="Для работы боковых кнопок мыши требуются права администратора",
            bg='#2b2b2b',
            fg='#FFA500',
            font=("Arial", 8)
        )
        info_label.pack(pady=5)
        
    def get_start_button_text(self):
        """Получение текста для кнопки старт/стоп"""
        if self.activation_type.get() == "keyboard":
            return f"СТАРТ ({self.hotkey.get()})"
        else:
            mouse_btn_name = "Mouse 4" if self.mouse_btn_var.get() == "x" else "Mouse 5"
            return f"СТАРТ ({mouse_btn_name})"
    
    def on_setting_changed(self):
        """Обработчик изменения любых настроек"""
        self.switch_activation_type()
        self.save_settings()
        
    def on_speed_changed(self, value):
        """Обработчик изменения скорости"""
        self.speed_label.config(text=f"Кликов в секунду: {float(value):.1f}")
        self.save_settings()
        
    def save_settings_manual(self):
        """Ручное сохранение настроек"""
        if self.save_settings():
            self.save_status_label.config(text="✓ Настройки сохранены", fg='#4CAF50')
            self.root.after(3000, lambda: self.save_status_label.config(text=""))
        else:
            self.save_status_label.config(text="✗ Ошибка сохранения", fg='#f44336')
            self.root.after(3000, lambda: self.save_status_label.config(text=""))
    
    def reset_settings(self):
        """Сброс настроек к значениям по умолчанию"""
        if messagebox.askyesno("Сброс настроек", "Вы уверены, что хотите сбросить все настройки?"):
            self.click_button.set("left")
            self.click_speed.set(1.0)
            self.hotkey.set("F6")
            self.activation_type.set("keyboard")
            self.mouse_btn_var.set("x")
            
            # Обновляем интерфейс
            self.speed_label.config(text="Кликов в секунду: 1.0")
            self.hotkey_label.config(text="Горячая клавиша: F6")
            self.switch_activation_type()
            
            # Сохраняем сброшенные настройки
            self.save_settings()
            self.save_status_label.config(text="✓ Настройки сброшены", fg='#FF9800')
            self.root.after(3000, lambda: self.save_status_label.config(text=""))
        
    def switch_activation_type(self):
        """Переключение типа активации"""
        # Останавливаем слушатель мыши если он есть
        self.stop_mouse_listener()
        
        # Удаляем старые привязки клавиатуры
        keyboard.unhook_all()
        
        # Скрываем оба фрейма
        self.keyboard_frame.pack_forget()
        self.mouse_frame.pack_forget()
        
        # Показываем нужный фрейм
        if self.activation_type.get() == "keyboard":
            self.keyboard_frame.pack(fill="x")
        else:
            self.mouse_frame.pack(fill="x")
        
        # Обновляем текст кнопки
        self.start_stop_btn.config(text=self.get_start_button_text())
        
        # Перепривязываем активацию
        self.bind_activation()
    
    def stop_mouse_listener(self):
        """Остановка слушателя мыши"""
        if self.mouse_listener:
            self.mouse_listener.stop()
            self.mouse_listener = None
    
    def start_mouse_listener(self):
        """Запуск слушателя мыши"""
        self.stop_mouse_listener()
        
        def on_click(x, y, button, pressed):
            # Проверяем, что это нужная нам боковая кнопка и она нажата
            if pressed and self.activation_type.get() == "mouse":
                target_button = self.mouse_btn_var.get()
                
                # В pynput: button.x1 и button.x2 для боковых кнопок
                if (target_button == "x" and button == pynput_mouse.Button.x1) or \
                   (target_button == "x2" and button == pynput_mouse.Button.x2):
                    # Вызываем переключение в главном потоке
                    self.root.after(0, self.toggle_clicking)
        
        # Создаем и запускаем слушатель
        self.mouse_listener = pynput_mouse.Listener(on_click=on_click)
        self.mouse_listener.start()
        
    def bind_activation(self):
        """Привязка активации кликера"""
        if self.activation_type.get() == "keyboard":
            self.stop_mouse_listener()
            keyboard.unhook_all()
            keyboard.on_press_key(self.hotkey.get().lower(), lambda _: self.toggle_clicking())
        else:
            keyboard.unhook_all()
            self.start_mouse_listener()
        
    def change_hotkey(self):
        """Изменение горячей клавиши"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Изменить горячую клавишу")
        dialog.geometry("300x150")
        dialog.resizable(False, False)
        dialog.configure(bg='#2b2b2b')
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="Нажмите новую клавишу",
            font=("Arial", 12),
            bg='#2b2b2b',
            fg='#ffffff'
        ).pack(pady=20)
        
        key_label = tk.Label(
            dialog,
            text="Ожидание...",
            font=("Arial", 14, "bold"),
            bg='#2b2b2b',
            fg='#4CAF50'
        )
        key_label.pack(pady=10)
        
        def on_key(event):
            if event.keysym not in ['Control_L', 'Control_R', 'Shift_L', 'Shift_R', 'Alt_L', 'Alt_R']:
                new_key = event.keysym
                
                # Устанавливаем новую клавишу
                self.hotkey.set(new_key)
                self.hotkey_label.config(text=f"Горячая клавиша: {new_key}")
                self.start_stop_btn.config(text=self.get_start_button_text())
                
                # Сохраняем настройки
                self.save_settings()
                
                # Перепривязываем активацию
                self.bind_activation()
                
                dialog.destroy()
        
        dialog.bind('<Key>', on_key)
        dialog.focus_set()
        
    def click_loop(self):
        """Цикл кликов с поддержкой высокой скорости"""
        while self.clicking:
            try:
                mouse.click(self.click_button.get())
                
                # Для очень высокой скорости используем более точный тайминг
                delay = 1.0 / self.click_speed.get()
                
                # Для скоростей выше 50 кликов/сек используем активное ожидание
                if self.click_speed.get() > 50:
                    end_time = time.perf_counter() + delay
                    while time.perf_counter() < end_time:
                        pass  # Активное ожидание для точности
                else:
                    time.sleep(delay)
            except Exception as e:
                print(f"Ошибка в цикле кликов: {e}")
                time.sleep(0.01)
            
    def toggle_clicking(self):
        """Включение/выключение кликера"""
        if not self.clicking:
            self.clicking = True
            self.click_thread = threading.Thread(target=self.click_loop, daemon=True)
            self.click_thread.start()
            
            self.status_label.config(text="Статус: Работает", fg='#4CAF50')
            
            if self.activation_type.get() == "keyboard":
                btn_text = f"СТОП ({self.hotkey.get()})"
            else:
                mouse_btn_name = "Mouse 4" if self.mouse_btn_var.get() == "x" else "Mouse 5"
                btn_text = f"СТОП ({mouse_btn_name})"
            
            self.start_stop_btn.config(
                text=btn_text,
                bg='#f44336',
                activebackground='#da190b'
            )
        else:
            self.clicking = False
            self.status_label.config(text="Статус: Остановлен", fg='#ff6b6b')
            
            if self.activation_type.get() == "keyboard":
                btn_text = f"СТАРТ ({self.hotkey.get()})"
            else:
                mouse_btn_name = "Mouse 4" if self.mouse_btn_var.get() == "x" else "Mouse 5"
                btn_text = f"СТАРТ ({mouse_btn_name})"
            
            self.start_stop_btn.config(
                text=btn_text,
                bg='#4CAF50',
                activebackground='#45a049'
            )
    
    def on_closing(self):
        """Закрытие программы"""
        self.clicking = False
        keyboard.unhook_all()
        self.stop_mouse_listener()
        
        # Сохраняем настройки перед выходом
        self.save_settings()
        
        self.root.destroy()

def main():
    # Проверяем, запущена ли программа с правами администратора
    import ctypes
    import sys
    
    def is_admin():
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    
    if not is_admin():
        # Запрашиваем права администратора
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1
        )
    else:
        root = tk.Tk()
        app = AutoClicker(root)
        
        # Установка иконки (опционально)
        try:
            root.iconbitmap(default='icon.ico')
        except:
            pass
        
        root.mainloop()

if __name__ == "__main__":
    main()