"""Класс бульдозера - робота для сгребания материала."""

from typing import Dict
from models.position import Position
from communication.command import Command, CommandStatus
from .base_agent import Agent


class Bulldozer(Agent):
    """Бульдозер - выполняет операции сгребания материала."""
    
    def __init__(self, agent_id: str, initial_position: Position):
        """Инициализировать бульдозер."""
        super().__init__(agent_id, initial_position)
        self.blade_height = 0.5  # Высота отвала
        self.blade_angle = 0.0  # Угол отвала
        self.operation_progress = 0.0  # Прогресс операции (0.0 - 1.0)
    
    def execute_command(self, command: Command) -> Dict:
        """
        Выполнить команду бульдозера.
        
        Поддерживаемые команды:
        - scrape: сгребание материала
        """
        if command.command_type == "scrape":
            return self._execute_scrape(command)
        else:
            return {
                "success": False,
                "message": f"Неизвестная команда для бульдозера: {command.command_type}"
            }
    
    def _execute_scrape(self, command: Command) -> Dict:
        """Выполнить команду сгребания материала."""
        material_type = command.parameters.get("material_type", "gravel")  # По умолчанию щебень
        
        # Выполняем операцию сгребания
        if self.operation_progress < 1.0:
            self.operation_progress += 0.03  # Прогресс операции
            return {
                "success": True,
                "completed": False,
                "message": f"Сгребание {material_type}: {int(self.operation_progress * 100)}%"
            }
        else:
            # Операция завершена
            self.operation_progress = 0.0
            return {
                "success": True,
                "completed": True,
                "message": f"{material_type.capitalize()} успешно сгребен в кучу"
            }
    
    def scrape_material(self, target_position: Position, material_type: str = "ore") -> Dict:
        """
        Сгребать материал в указанной позиции.
        
        Args:
            target_position: Позиция для сгребания
            material_type: Тип материала
            
        Returns:
            dict: Результат операции
        """
        # Это метод для прямого вызова (без команды)
        return self._execute_scrape(Command("scrape", self.agent_id, {
            "target_position": target_position.to_dict(),
            "material_type": material_type
        }))
    
    def adjust_blade(self, height: float, angle: float):
        """Настроить параметры отвала."""
        self.blade_height = max(0, min(1, height))
        self.blade_angle = angle
    
    def get_operational_params(self) -> Dict:
        """Получить операционные параметры бульдозера."""
        return {
            "blade_height": self.blade_height,
            "blade_angle": self.blade_angle,
            "operation_progress": self.operation_progress
        }
    
    def update(self, delta_time: float):
        """Обновить состояние бульдозера."""
        super().update(delta_time)

