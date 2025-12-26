"""Главный файл запуска симулятора мультиагентной системы."""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
import math
from typing import Dict, Optional

from models.position import Position
from models.polygon_boundary import PolygonBoundary
from agents.bulldozer import Bulldozer
from agents.loader import Loader
from agents.truck import Truck
from perception.camera_interface import CameraInterface
from perception.perception_system import PerceptionSystem
from core.central_controller import CentralController
from core.auto_planner import AutoPlanner
from visualization.visualization_system import VisualizationSystem
from communication.command import Command
from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk


class SimulatorGUI:
    """Графический интерфейс симулятора."""
    
    def __init__(self, root):
        """Инициализировать GUI."""
        self.root = root
        self.root.title("Симулятор Мультиагентной Системы")
        self.root.geometry("1600x950")
        
        # Настройки масштаба и шрифтов
        self.ui_scale = 1.0  # Масштаб интерфейса
        self.font_size = 10  # Размер шрифта
        self._update_fonts()
        
        # Флаги управления
        self.is_running = False
        self.auto_mode = False
        self.simulation_thread = None
        
        # Инициализация системы
        self._initialize_system()
        
        # Создание интерфейса
        self._create_gui()
        
        # Запуск обновления визуализации
        self._update_visualization_loop()
    
    def _update_fonts(self):
        """Обновить размеры шрифтов в зависимости от масштаба."""
        self.font_normal = ("TkDefaultFont", int(self.font_size))
        self.font_small = ("TkDefaultFont", int(self.font_size * 0.9))
        self.font_large = ("TkDefaultFont", int(self.font_size * 1.2))
    
    def _initialize_system(self):
        """Инициализировать компоненты системы."""
        # Создание границ полигона (прямоугольный полигон)
        boundary_vertices = [
            Position(0, 0),
            Position(50, 0),
            Position(50, 40),
            Position(0, 40)
        ]
        self.boundary = PolygonBoundary(boundary_vertices)
        
        # Создание камеры
        camera_position = Position(25, 20, 10)  # Камера в центре сверху
        self.camera = CameraInterface("camera_01", camera_position)
        
        # Создание системы восприятия
        self.perception_system = PerceptionSystem(self.camera, self.boundary)
        
        # Создание центрального контроллера
        self.controller = CentralController(self.perception_system, control_loop_frequency=20.0)
        
        # Создание автоматического планировщика
        self.auto_planner = AutoPlanner(self.controller)
        
        # Создание системы визуализации
        self.visualization = VisualizationSystem(self.controller, self.boundary)
        
        # Создание начальных агентов
        self._create_initial_agents()
    
    def _create_initial_agents(self):
        """Создать начальных агентов в системе."""
        # Бульдозер
        bulldozer = Bulldozer("bulldozer_01", Position(10, 10))
        self.controller.register_agent(bulldozer)
        
        # Погрузчик
        loader = Loader("loader_01", Position(20, 10))
        self.controller.register_agent(loader)
        
        # Грузовик
        truck = Truck("truck_01", Position(30, 10))
        self.controller.register_agent(truck)
    
    def _create_gui(self):
        """Создать элементы графического интерфейса."""
        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding=f"{int(10*self.ui_scale)}")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Левая панель с визуализацией
        viz_frame = ttk.Frame(main_frame)
        viz_frame.grid(row=0, column=0, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, int(10*self.ui_scale)))
        main_frame.columnconfigure(0, weight=3)
        main_frame.rowconfigure(0, weight=1)
        
        # Canvas для matplotlib
        fig_size = (10 * self.ui_scale, 7 * self.ui_scale)
        self.visualization.initialize_figure(figure_size=fig_size)
        canvas = self.visualization.get_canvas_for_tkinter(viz_frame)
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # Toolbar для matplotlib
        toolbar = NavigationToolbar2Tk(canvas, viz_frame)
        toolbar.update()
        
        # Правая панель управления
        control_frame = ttk.LabelFrame(main_frame, text="Управление", padding=f"{int(10*self.ui_scale)}")
        control_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(1, weight=1)
        
        # Кнопки управления
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=(0, int(10*self.ui_scale)))
        
        self.start_button = ttk.Button(button_frame, text="▶ Запустить", command=self.start_simulation)
        self.start_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.stop_button = ttk.Button(button_frame, text="⏸ Остановить", command=self.stop_simulation, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.reset_button = ttk.Button(button_frame, text="⟲ Сброс", command=self.reset_simulation)
        self.reset_button.pack(side=tk.LEFT, padx=5)
        
        # Кнопка автоматического режима
        self.auto_button = ttk.Button(button_frame, text="🤖 Авто", command=self.toggle_auto_mode)
        self.auto_button.pack(side=tk.LEFT, padx=5)
        
        # Настройки масштаба и шрифтов
        settings_frame = ttk.LabelFrame(control_frame, text="Настройки отображения", padding=f"{int(10*self.ui_scale)}")
        settings_frame.pack(fill=tk.X, pady=(0, int(10*self.ui_scale)))
        
        # Масштаб интерфейса
        scale_frame = ttk.Frame(settings_frame)
        scale_frame.pack(fill=tk.X, pady=5)
        ttk.Label(scale_frame, text="Масштаб:").pack(side=tk.LEFT, padx=(0, 5))
        self.scale_var = tk.DoubleVar(value=self.ui_scale)
        scale_scale = ttk.Scale(scale_frame, from_=0.7, to=1.5, variable=self.scale_var, 
                               orient=tk.HORIZONTAL, command=self._on_scale_change, length=150)
        scale_scale.pack(side=tk.LEFT, padx=5)
        self.scale_label = ttk.Label(scale_frame, text=f"{self.ui_scale:.1f}x")
        self.scale_label.pack(side=tk.LEFT, padx=5)
        
        # Размер шрифта
        font_frame = ttk.Frame(settings_frame)
        font_frame.pack(fill=tk.X, pady=5)
        ttk.Label(font_frame, text="Шрифт:").pack(side=tk.LEFT, padx=(0, 5))
        self.font_var = tk.IntVar(value=self.font_size)
        font_scale = ttk.Scale(font_frame, from_=8, to=16, variable=self.font_var,
                              orient=tk.HORIZONTAL, command=self._on_font_change, length=150)
        font_scale.pack(side=tk.LEFT, padx=5)
        self.font_label = ttk.Label(font_frame, text=f"{self.font_size}pt")
        self.font_label.pack(side=tk.LEFT, padx=5)
        
        # Секция команд
        command_frame = ttk.LabelFrame(control_frame, text="Отправка команд", padding=f"{int(10*self.ui_scale)}")
        command_frame.pack(fill=tk.BOTH, expand=True, pady=(0, int(10*self.ui_scale)))
        
        # Выбор агента
        ttk.Label(command_frame, text="Агент:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.agent_var = tk.StringVar(value="bulldozer_01")
        agent_combo = ttk.Combobox(command_frame, textvariable=self.agent_var, 
                                  values=["bulldozer_01", "loader_01", "truck_01"], state="readonly")
        agent_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        command_frame.columnconfigure(1, weight=1)
        
        # Тип команды
        ttk.Label(command_frame, text="Команда:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.command_var = tk.StringVar(value="move_forward")
        
        # Параметры команды (зависят от типа команды) - создаем сначала
        self.param_frame = ttk.Frame(command_frame)
        self.param_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Создаем команды в зависимости от агента
        agent_combo.bind("<<ComboboxSelected>>", self._update_command_list)
        self.command_combo = ttk.Combobox(command_frame, textvariable=self.command_var, state="readonly")
        self.command_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        self.command_combo.bind("<<ComboboxSelected>>", self._update_parameters)
        self._update_command_list()
        
        # Кнопка отправки команды
        send_button = ttk.Button(command_frame, text="Отправить команду", command=self.send_command)
        send_button.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Лог событий
        log_frame = ttk.LabelFrame(control_frame, text="Лог событий", padding=f"{int(10*self.ui_scale)}")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=40, wrap=tk.WORD, font=self.font_normal)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log("Система инициализирована")
        self.log("Готов к запуску")
    
    def _on_scale_change(self, value):
        """Обработчик изменения масштаба."""
        self.ui_scale = float(value)
        self.scale_label.config(text=f"{self.ui_scale:.1f}x")
        # Обновляем размер фигуры matplotlib
        if self.visualization.figure:
            self.visualization.figure.set_size_inches(10 * self.ui_scale, 7 * self.ui_scale)
            if self.visualization.canvas:
                self.visualization.canvas.draw()
    
    def _on_font_change(self, value):
        """Обработчик изменения размера шрифта."""
        self.font_size = int(float(value))
        self.font_label.config(text=f"{self.font_size}pt")
        self._update_fonts()
        # Обновляем шрифт в логе
        self.log_text.config(font=self.font_normal)
    
    def _update_command_list(self, event=None):
        """Обновить список команд в зависимости от выбранного агента."""
        agent_type = self.agent_var.get()
        
        if "bulldozer" in agent_type:
            commands = ["move_forward", "turn", "scrape"]
        elif "loader" in agent_type:
            commands = ["move_forward", "turn", "load", "unload"]
        elif "truck" in agent_type:
            commands = ["move_forward", "turn", "transport_load", "transport_unload"]
        else:
            commands = ["move_forward", "turn"]
        
        self.command_combo['values'] = commands
        if commands:
            self.command_var.set(commands[0])
        self._update_parameters()
    
    def _update_parameters(self, event=None):
        """Обновить поля параметров в зависимости от типа команды."""
        # Проверяем, что param_frame существует
        if not hasattr(self, 'param_frame'):
            return
        
        # Очищаем предыдущие параметры
        for widget in self.param_frame.winfo_children():
            widget.destroy()
        
        command_type = self.command_var.get()
        
        if command_type == "move_forward":
            ttk.Label(self.param_frame, text="Расстояние (м):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
            self.param1_var = tk.StringVar(value="5.0")
            ttk.Entry(self.param_frame, textvariable=self.param1_var, width=12).grid(row=0, column=1, padx=5, pady=5)
        
        elif command_type == "turn":
            ttk.Label(self.param_frame, text="Угол (градусы):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
            self.param1_var = tk.StringVar(value="90")
            ttk.Entry(self.param_frame, textvariable=self.param1_var, width=12).grid(row=0, column=1, padx=5, pady=5)
        
        elif command_type == "scrape":
            ttk.Label(self.param_frame, text="Тип материала:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
            self.param1_var = tk.StringVar(value="gravel")
            ttk.Entry(self.param_frame, textvariable=self.param1_var, width=12).grid(row=0, column=1, padx=5, pady=5)
        
        elif command_type in ["load", "transport_load"]:
            ttk.Label(self.param_frame, text="Количество:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
            self.param1_var = tk.StringVar(value="10.0" if command_type == "load" else "50.0")
            ttk.Entry(self.param_frame, textvariable=self.param1_var, width=12).grid(row=0, column=1, padx=5, pady=5)
        
        elif command_type in ["unload", "transport_unload"]:
            # Нет параметров
            self.param1_var = None
    
    def log(self, message: str):
        """Добавить сообщение в лог."""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
    
    def toggle_auto_mode(self):
        """Переключить автоматический режим."""
        self.auto_mode = not self.auto_mode
        if self.auto_mode:
            self.auto_button.config(text="🤖 Авто (вкл)")
            self.log("Автоматический режим включен")
        else:
            self.auto_button.config(text="🤖 Авто (выкл)")
            self.log("Автоматический режим выключен")
    
    def start_simulation(self):
        """Запустить симуляцию."""
        if not self.is_running:
            self.is_running = True
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            
            # Если включен автоматический режим, планируем задачи
            if self.auto_mode:
                self.log("Генерация автоматического плана...")
                commands_dict = self.auto_planner.plan_full_cycle()
                self.auto_planner.apply_commands_to_agents(commands_dict)
                self.log(f"Автоматический план применен для {len(commands_dict)} агентов")
            
            self.controller.start_control_loop()
            self.simulation_thread = threading.Thread(target=self._simulation_loop, daemon=True)
            self.simulation_thread.start()
            self.log("Симуляция запущена")
    
    def stop_simulation(self):
        """Остановить симуляцию."""
        if self.is_running:
            self.is_running = False
            self.controller.stop_control_loop()
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.log("Симуляция остановлена")
    
    def reset_simulation(self):
        """Сбросить симуляцию."""
        self.stop_simulation()
        time.sleep(0.5)
        
        # Пересоздать агентов
        self.controller.agents.clear()
        self._create_initial_agents()
        
        self.visualization.update_visualization()
        self.log("Симуляция сброшена")
    
    def _simulation_loop(self):
        """Основной цикл симуляции."""
        last_time = time.time()
        
        while self.is_running:
            current_time = time.time()
            delta_time = current_time - last_time
            last_time = current_time
            
            # Обновление системы
            self.controller.update_system_state(delta_time)
            
            # Небольшая задержка для контроля частоты
            time.sleep(0.05)  # ~20 FPS
    
    def _update_visualization_loop(self):
        """Цикл обновления визуализации."""
        self.visualization.update_visualization()
        self.root.after(100, self._update_visualization_loop)  # Обновление каждые 100 мс
    
    def send_command(self):
        """Отправить команду агенту."""
        try:
            agent_id = self.agent_var.get()
            command_type = self.command_var.get()
            
            # Создание параметров команды
            parameters = {"priority": 5}
            
            if command_type == "move_forward":
                distance = float(self.param1_var.get())
                parameters["distance"] = distance
                command = Command(command_type, agent_id, parameters)
            
            elif command_type == "turn":
                angle_degrees = float(self.param1_var.get())
                parameters["angle"] = math.radians(angle_degrees)
                parameters["unit"] = "radians"
                command = Command(command_type, agent_id, parameters)
            
            elif command_type == "scrape":
                material_type = self.param1_var.get()
                parameters["material_type"] = material_type
                command = Command(command_type, agent_id, parameters)
            
            elif command_type == "load":
                amount = float(self.param1_var.get())
                parameters["amount"] = amount
                command = Command(command_type, agent_id, parameters)
            
            elif command_type == "unload":
                command = Command(command_type, agent_id, parameters)
            
            elif command_type == "transport_load":
                amount = float(self.param1_var.get())
                parameters["amount"] = amount
                parameters["material_type"] = "gravel"
                command = Command(command_type, agent_id, parameters)
            
            elif command_type == "transport_unload":
                command = Command(command_type, agent_id, parameters)
            
            else:
                messagebox.showerror("Ошибка", f"Неизвестный тип команды: {command_type}")
                return
            
            # Отправка команды
            success = self.controller.send_command_to_agent(agent_id, command)
            
            if success:
                self.log(f"Команда '{command_type}' отправлена {agent_id}")
            else:
                self.log(f"Ошибка: не удалось отправить команду {agent_id}")
                messagebox.showerror("Ошибка", "Не удалось отправить команду")
        
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректные параметры: {str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при отправке команды: {str(e)}")


def main():
    """Главная функция запуска."""
    root = tk.Tk()
    app = SimulatorGUI(root)
    
    # Обработка закрытия окна
    def on_closing():
        app.stop_simulation()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
