"""Класс погрузчика - робота для загрузки материала."""

from typing import Dict
from models.position import Position
from communication.command import Command
from .base_agent import Agent


class Loader(Agent):
    """Погрузчик - осуществляет загрузку материала."""
    
    def __init__(self, agent_id: str, initial_position: Position):
        """Инициализировать погрузчик."""
        super().__init__(agent_id, initial_position)
        self.bucket_capacity = 10.0  # Вместимость ковша
        self.bucket_angle = 0.0  # Угол ковша
        self.current_load = 0.0  # Текущая загрузка
        self.operation_progress = 0.0
    
    def execute_command(self, command: Command) -> Dict:
        """
        Выполнить команду погрузчика.
        
        Поддерживаемые команды:
        - load: загрузка материала
        - unload: разгрузка материала
        """
        if command.command_type == "load":
            return self._execute_load(command)
        elif command.command_type == "unload":
            return self._execute_unload(command)
        else:
            return {
                "success": False,
                "message": f"Неизвестная команда для погрузчика: {command.command_type}"
            }
    
    def _execute_load(self, command: Command) -> Dict:
        """Выполнить команду загрузки материала."""
        amount = command.parameters.get("amount", self.bucket_capacity)
        
        # Загружаем материал
        if self.current_load < self.bucket_capacity:
            if self.operation_progress < 1.0:
                self.operation_progress += 0.05
                return {
                    "success": True,
                    "completed": False,
                    "message": f"Загрузка: {int(self.operation_progress * 100)}%"
                }
            else:
                # Загрузка завершена
                self.current_load = min(self.bucket_capacity, self.current_load + amount)
                self.operation_progress = 0.0
                return {
                    "success": True,
                    "completed": True,
                    "message": f"Загружено {self.current_load:.1f} единиц материала"
                }
        
        return {
            "success": True,
            "completed": True,
            "message": "Ковш уже полон"
        }
    
    def _execute_unload(self, command: Command) -> Dict:
        """Выполнить команду разгрузки материала."""
        # Разгружаем материал
        if self.current_load > 0:
            if self.operation_progress < 1.0:
                self.operation_progress += 0.05
                return {
                    "success": True,
                    "completed": False,
                    "message": f"Разгрузка: {int(self.operation_progress * 100)}%"
                }
            else:
                # Разгрузка завершена
                unloaded = self.current_load
                self.current_load = 0.0
                self.operation_progress = 0.0
                return {
                    "success": True,
                    "completed": True,
                    "message": f"Разгружено {unloaded:.1f} единиц материала"
                }
        
        return {
            "success": True,
            "completed": True,
            "message": "Ковш пуст"
        }
    
    def adjust_bucket(self, angle: float):
        """Настроить угол ковша."""
        self.bucket_angle = angle
    
    def get_operational_params(self) -> Dict:
        """Получить операционные параметры погрузчика."""
        return {
            "bucket_capacity": self.bucket_capacity,
            "current_load": self.current_load,
            "bucket_angle": self.bucket_angle,
            "load_percentage": (self.current_load / self.bucket_capacity) * 100
        }
    
    def update(self, delta_time: float):
        """Обновить состояние погрузчика."""
        super().update(delta_time)

