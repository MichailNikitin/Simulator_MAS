"""Класс для представления состояния робота."""

from datetime import datetime
from typing import Dict, Optional
from .position import Position


class RobotState:
    """Представляет состояние робота в определенный момент времени."""
    
    def __init__(self, agent_id: str, position: Position):
        """
        Инициализировать состояние робота.
        
        Args:
            agent_id: Уникальный идентификатор агента
            position: Текущая позиция робота
        """
        self.agent_id = agent_id
        self.position = position
        self.orientation = 0.0  # Угол в радианах
        self.status = "idle"  # idle, busy, error, charging
        self.battery_level = 100.0
        self.metadata: Dict = {}
        self.timestamp = datetime.now()
    
    def update(self, position: Position, orientation: float, status: str):
        """
        Обновить состояние робота.
        
        Args:
            position: Новая позиция
            orientation: Новая ориентация (в радианах)
            status: Новый статус
        """
        self.position = position
        self.orientation = orientation
        self.status = status
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict:
        """Преобразовать состояние в словарь."""
        return {
            "agent_id": self.agent_id,
            "position": self.position.to_dict(),
            "orientation": self.orientation,
            "status": self.status,
            "battery_level": self.battery_level,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'RobotState':
        """Создать состояние из словаря."""
        state = cls(data["agent_id"], Position.from_dict(data["position"]))
        state.orientation = data.get("orientation", 0.0)
        state.status = data.get("status", "idle")
        state.battery_level = data.get("battery_level", 100.0)
        state.metadata = data.get("metadata", {})
        return state

