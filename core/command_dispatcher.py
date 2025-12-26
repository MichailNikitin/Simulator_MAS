"""Диспетчер команд для распределения команд агентам."""

from typing import List, Dict, TYPE_CHECKING
from communication.command import Command

if TYPE_CHECKING:
    from core.central_controller import CentralController


class CommandDispatcher:
    """Диспетчер команд для управления распределением команд."""
    
    def __init__(self, controller: 'CentralController'):
        """
        Инициализировать диспетчер команд.
        
        Args:
            controller: Центральный контроллер
        """
        self.controller = controller
        self.command_priorities = {}
    
    def dispatch_command(self, command: Command) -> bool:
        """
        Отправить команду агенту.
        
        Args:
            command: Команда для отправки
            
        Returns:
            bool: True если команда успешно отправлена
        """
        if not self.validate_command(command):
            return False
        
        agent = self.controller.get_agent(command.target_agent_id)
        if agent:
            agent.add_command(command)
            return True
        
        return False
    
    def dispatch_batch(self, commands: List[Command]) -> Dict[str, bool]:
        """
        Отправить пакет команд.
        
        Args:
            commands: Список команд
            
        Returns:
            dict: Результаты отправки для каждой команды
        """
        results = {}
        for command in commands:
            success = self.dispatch_command(command)
            results[command.target_agent_id] = success
        return results
    
    def validate_command(self, command: Command) -> bool:
        """
        Проверить валидность команды.
        
        Args:
            command: Команда для проверки
            
        Returns:
            bool: True если команда валидна
        """
        if not command.validate():
            return False
        
        # Проверяем, существует ли агент
        agent = self.controller.get_agent(command.target_agent_id)
        if not agent:
            return False
        
        return True
    
    def prioritize_command(self, command: Command) -> int:
        """
        Определить приоритет команды.
        
        Args:
            command: Команда
            
        Returns:
            int: Приоритет команды
        """
        return command.priority

