"""Система визуализации для отображения состояния системы оператору."""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np
from typing import Dict, Optional
import math

from core.central_controller import CentralController
from models.polygon_boundary import PolygonBoundary
from agents.base_agent import Agent
from models.robot_state import RobotState


class VisualizationSystem:
    """Система визуализации состояния мультиагентной системы."""
    
    def __init__(self, controller: CentralController, boundary: PolygonBoundary, config: Optional[Dict] = None):
        """
        Инициализировать систему визуализации.
        
        Args:
            controller: Центральный контроллер
            boundary: Границы полигона
            config: Конфигурация визуализации
        """
        self.controller = controller
        self.boundary = boundary
        self.config = config or {}
        
        self.figure: Optional[plt.Figure] = None
        self.axes: Optional[plt.Axes] = None
        self.canvas: Optional[FigureCanvasTkAgg] = None
        
        # Цвета для разных типов агентов
        self.agent_colors = {
            "Bulldozer": "#FF6B6B",  # Красный
            "Loader": "#4ECDC4",     # Голубой
            "Truck": "#FFE66D"       # Желтый
        }
        
        # Иконки для агентов
        self.agent_icons = {
            "Bulldozer": "■",
            "Loader": "▲",
            "Truck": "◆"
        }
    
    def initialize_figure(self, figure_size: tuple = (12, 8)):
        """Инициализировать фигуру matplotlib."""
        self.figure, self.axes = plt.subplots(figsize=figure_size)
        self.axes.set_aspect('equal')
        self.axes.set_xlabel('X координата (м)')
        self.axes.set_ylabel('Y координата (м)')
        self.axes.set_title('Мультиагентная Система - Рудообогатительный Полигон')
        self.axes.grid(True, alpha=0.3)
    
    def get_canvas_for_tkinter(self, parent):
        """Получить canvas для встраивания в tkinter."""
        if self.figure is None:
            self.initialize_figure()
        
        self.canvas = FigureCanvasTkAgg(self.figure, parent)
        return self.canvas
    
    def render_frame(self):
        """Отрисовать один кадр."""
        if self.axes is None:
            return
        
        # Очистить оси
        self.axes.clear()
        self.axes.set_aspect('equal')
        self.axes.set_xlabel('X координата (м)')
        self.axes.set_ylabel('Y координата (м)')
        self.axes.set_title('Мультиагентная Система - Рудообогатительный Полигон')
        self.axes.grid(True, alpha=0.3)
        
        # Отрисовать границы полигона
        self.draw_polygon_boundary()
        
        # Отрисовать всех агентов
        agents = self.controller.get_all_agents()
        robot_states = self.controller.perception_system.get_all_robot_states()
        
        for agent_id, agent in agents.items():
            robot_state = robot_states.get(agent_id)
            if robot_state:
                self.draw_agent(agent, robot_state)
        
        # Отрисовать легенду
        self.draw_legend()
        
        # Автоматическое масштабирование
        bounds = self.boundary.get_bounds()
        margin = 5
        self.axes.set_xlim(bounds["min_x"] - margin, bounds["max_x"] + margin)
        self.axes.set_ylim(bounds["min_y"] - margin, bounds["max_y"] + margin)
        
        # Обновить canvas если он есть
        if self.canvas:
            self.canvas.draw()
    
    def draw_polygon_boundary(self):
        """Отрисовать границы полигона."""
        vertices = self.boundary.get_vertices_list()
        vertices.append(vertices[0])  # Замкнуть многоугольник
        
        polygon = patches.Polygon(vertices, closed=True, fill=False, 
                                 edgecolor='black', linewidth=2, linestyle='--')
        self.axes.add_patch(polygon)
    
    def draw_agent(self, agent: Agent, state: RobotState):
        """
        Отрисовать агента на карте.
        
        Args:
            agent: Объект агента
            state: Состояние робота
        """
        agent_type = agent.__class__.__name__
        color = self.agent_colors.get(agent_type, "#888888")
        icon = self.agent_icons.get(agent_type, "●")
        
        x, y = state.position.x, state.position.y
        orientation = state.orientation
        
        # Отрисовка агента как стрелки
        arrow_length = 2.0
        dx = math.cos(orientation) * arrow_length
        dy = math.sin(orientation) * arrow_length
        
        # Тело агента (круг или квадрат)
        if agent_type == "Bulldozer":
            # Бульдозер - квадрат
            square = patches.Rectangle((x - 1, y - 1), 2, 2, 
                                     angle=math.degrees(orientation),
                                     rotation_point=(x, y),
                                     facecolor=color, edgecolor='black', linewidth=1.5, alpha=0.7)
            self.axes.add_patch(square)
        else:
            # Погрузчик и грузовик - круги
            circle = patches.Circle((x, y), 1.2, facecolor=color, 
                                   edgecolor='black', linewidth=1.5, alpha=0.7)
            self.axes.add_patch(circle)
        
        # Стрелка направления
        self.axes.arrow(x, y, dx, dy, head_width=0.8, head_length=0.6, 
                       fc='black', ec='black', linewidth=1.5)
        
        # ID агента
        self.axes.text(x, y - 2.5, agent.agent_id, ha='center', va='top', 
                      fontsize=8, fontweight='bold', 
                      bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
        
        # Статус и дополнительная информация
        info_text = f"{state.status}"
        if hasattr(agent, 'current_cargo') and agent.current_cargo > 0:
            info_text += f"\nГруз: {agent.current_cargo:.1f}"
        elif hasattr(agent, 'current_load') and agent.current_load > 0:
            info_text += f"\nНагрузка: {agent.current_load:.1f}"
        
        self.axes.text(x, y + 2.5, info_text, ha='center', va='bottom',
                      fontsize=7, 
                      bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.6))
        
        # Индикатор батареи
        battery_color = 'green' if state.battery_level > 30 else 'orange' if state.battery_level > 10 else 'red'
        battery_x = x + 1.8
        battery_y = y + 1.8
        battery_rect = patches.Rectangle((battery_x, battery_y), 0.5, 0.3 * (state.battery_level / 100),
                                        facecolor=battery_color, edgecolor='black', linewidth=0.5)
        self.axes.add_patch(battery_rect)
    
    def draw_legend(self):
        """Отрисовать легенду."""
        legend_elements = []
        for agent_type, color in self.agent_colors.items():
            icon = self.agent_icons.get(agent_type, "●")
            legend_elements.append(
                patches.Patch(facecolor=color, edgecolor='black', label=f"{icon} {agent_type}")
            )
        
        self.axes.legend(handles=legend_elements, loc='upper right', fontsize=9)
    
    def update_visualization(self):
        """Обновить визуализацию."""
        self.render_frame()
    
    def save_frame(self, filename: str):
        """
        Сохранить текущий кадр в файл.
        
        Args:
            filename: Имя файла для сохранения
        """
        if self.figure:
            self.figure.savefig(filename, dpi=150, bbox_inches='tight')

