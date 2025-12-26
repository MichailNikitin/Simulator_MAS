"""Класс грузовика - робота для транспортировки материала."""

from typing import Dict, Optional
from models.position import Position
from communication.command import Command
from .base_agent import Agent


class Truck(Agent):
    """Грузовик - транспортирует материал."""
    
    def __init__(self, agent_id: str, initial_position: Position):
        """Инициализировать грузовик."""
        super().__init__(agent_id, initial_position)
        self.cargo_capacity = 50.0  # Вместимость кузова
        self.current_cargo = 0.0  # Текущий груз
        self.cargo_type: Optional[str] = None
        self.operation_progress = 0.0
        self.speed = 2.0  # Грузовик быстрее других
        self._transport_state = "idle"  # idle, loading, loaded, unloading
    
    def execute_command(self, command: Command) -> Dict:
        """
        Выполнить команду грузовика.
        
        Поддерживаемые команды:
        - transport_load: загрузка материала для транспортировки
        - transport_unload: разгрузка материала
        """
        if command.command_type == "transport_load":
            return self._execute_transport_load(command)
        elif command.command_type == "transport_unload":
            return self._execute_transport_unload(command)
        else:
            return {
                "success": False,
                "message": f"Неизвестная команда для грузовика: {command.command_type}"
            }
    
    def _execute_transport_load(self, command: Command) -> Dict:
        """Выполнить команду загрузки для транспортировки."""
        amount = command.parameters.get("amount", self.cargo_capacity)
        material_type = command.parameters.get("material_type", "gravel")
        
        if self.current_cargo >= self.cargo_capacity:
            return {"success": True, "completed": True, "message": "Грузовик уже загружен"}
        
        # Загружаем материал
        if self.operation_progress < 1.0:
            self.operation_progress += 0.05
            return {
                "success": True,
                "completed": False,
                "message": f"Загрузка: {int(self.operation_progress * 100)}%"
            }
        else:
            # Загрузка завершена
            self.current_cargo = min(self.cargo_capacity, self.current_cargo + amount)
            self.cargo_type = material_type
            self.operation_progress = 0.0
            self._transport_state = "loaded"
            return {
                "success": True,
                "completed": True,
                "message": f"Загружено {self.current_cargo:.1f} единиц {material_type}"
            }
    
    def _execute_transport_unload(self, command: Command) -> Dict:
        """Выполнить команду разгрузки транспортированного материала."""
        if self.current_cargo == 0:
            return {"success": True, "completed": True, "message": "Грузовик пуст"}
        
        material_type = self.cargo_type or "gravel"
        
        # Разгружаем материал
        if self.operation_progress < 1.0:
            self.operation_progress += 0.05
            return {
                "success": True,
                "completed": False,
                "message": f"Разгрузка: {int(self.operation_progress * 100)}%"
            }
        else:
            # Разгрузка завершена
            unloaded = self.current_cargo
            self.current_cargo = 0.0
            self.cargo_type = None
            self.operation_progress = 0.0
            self._transport_state = "idle"
            return {
                "success": True,
                "completed": True,
                "message": f"Разгружено {unloaded:.1f} единиц {material_type}"
            }
    
    def get_operational_params(self) -> Dict:
        """Получить операционные параметры грузовика."""
        return {
            "cargo_capacity": self.cargo_capacity,
            "current_cargo": self.current_cargo,
            "cargo_type": self.cargo_type,
            "load_percentage": (self.current_cargo / self.cargo_capacity) * 100 if self.cargo_capacity > 0 else 0
        }
    
    def update(self, delta_time: float):
        """Обновить состояние грузовика."""
        super().update(delta_time)

