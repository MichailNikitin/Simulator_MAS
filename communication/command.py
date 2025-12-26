"""Класс команды для управления агентами."""

from datetime import datetime
from enum import Enum
from typing import Dict, Optional
from abc import ABC, abstractmethod


class CommandStatus(Enum):
    """Статусы выполнения команды."""
    PENDING = "pending"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Command:
    """Базовый класс команды для агентов."""
    
    def __init__(self, command_type: str, target_agent_id: str, parameters: Dict):
        """
        Инициализировать команду.
        
        Args:
            command_type: Тип команды (например, "move", "scrape", "load")
            target_agent_id: ID целевого агента
            parameters: Параметры команды в виде словаря
        """
        self.command_type = command_type
        self.target_agent_id = target_agent_id
        self.parameters = parameters
        self.timestamp = datetime.now()
        self.priority = parameters.get("priority", 5)  # По умолчанию средний приоритет
        self.status = CommandStatus.PENDING
        self.result: Optional[Dict] = None
        self.error_message: Optional[str] = None
    
    def validate(self) -> bool:
        """
        Проверить валидность команды.
        
        Returns:
            bool: True если команда валидна
        """
        if not self.command_type:
            return False
        if not self.target_agent_id:
            return False
        if not isinstance(self.parameters, dict):
            return False
        return True
    
    def to_dict(self) -> Dict:
        """Преобразовать команду в словарь для передачи."""
        return {
            "command_type": self.command_type,
            "target_agent_id": self.target_agent_id,
            "parameters": self.parameters,
            "timestamp": self.timestamp.isoformat(),
            "priority": self.priority,
            "status": self.status.value
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Command':
        """Создать команду из словаря."""
        command = cls(
            data["command_type"],
            data["target_agent_id"],
            data.get("parameters", {})
        )
        if "priority" in data:
            command.priority = data["priority"]
        if "status" in data:
            command.status = CommandStatus(data["status"])
        return command
    
    def __str__(self) -> str:
        return f"Command(type={self.command_type}, agent={self.target_agent_id}, status={self.status.value})"
    
    def __repr__(self) -> str:
        return self.__str__()

