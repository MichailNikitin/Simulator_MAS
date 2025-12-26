"""Центральный контроллер всей мультиагентной системы."""

from typing import Dict, Optional
from threading import Thread
import time

from agents.base_agent import Agent
from perception.perception_system import PerceptionSystem
from core.command_dispatcher import CommandDispatcher
from communication.command import Command


class CentralController:
    """Центральный контроллер всей мультиагентной системы."""
    
    def __init__(self, perception: PerceptionSystem, control_loop_frequency: float = 10.0):
        """
        Инициализировать центральный контроллер.
        
        Args:
            perception: Система восприятия
            control_loop_frequency: Частота цикла управления (Гц)
        """
        self.agents: Dict[str, Agent] = {}
        self.perception_system = perception
        self.command_dispatcher = CommandDispatcher(self)
        self.control_loop_frequency = control_loop_frequency
        self.is_running = False
        self.control_thread: Optional[Thread] = None
        self.last_update_time = time.time()
    
    def register_agent(self, agent: Agent):
        """
        Зарегистрировать агента в системе.
        
        Args:
            agent: Агент для регистрации
        """
        self.agents[agent.agent_id] = agent
    
    def unregister_agent(self, agent_id: str):
        """
        Отменить регистрацию агента.
        
        Args:
            agent_id: ID агента
        """
        if agent_id in self.agents:
            del self.agents[agent_id]
    
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """
        Получить агента по ID.
        
        Args:
            agent_id: ID агента
            
        Returns:
            Agent или None если агент не найден
        """
        return self.agents.get(agent_id)
    
    def get_all_agents(self) -> Dict[str, Agent]:
        """
        Получить всех агентов.
        
        Returns:
            dict: Словарь всех агентов
        """
        return self.agents.copy()
    
    def send_command_to_agent(self, agent_id: str, command: Command) -> bool:
        """
        Отправить команду конкретному агенту.
        
        Args:
            agent_id: ID агента
            command: Команда для отправки
            
        Returns:
            bool: True если команда отправлена успешно
        """
        return self.command_dispatcher.dispatch_command(command)
    
    def start_control_loop(self):
        """Запустить основной цикл управления."""
        if not self.is_running:
            self.is_running = True
            self.control_thread = Thread(target=self._control_loop, daemon=True)
            self.control_thread.start()
    
    def stop_control_loop(self):
        """Остановить цикл управления."""
        self.is_running = False
        if self.control_thread:
            self.control_thread.join(timeout=1.0)
    
    def _control_loop(self):
        """Основной цикл управления системой."""
        period = 1.0 / self.control_loop_frequency
        
        while self.is_running:
            start_time = time.time()
            current_time = time.time()
            delta_time = current_time - self.last_update_time
            self.last_update_time = current_time
            
            # 1. Регистрируем агентов в системе восприятия
            self.perception_system.register_agents(self.agents)
            
            # 2. Обновляем восприятие
            self.perception_system.update_perception()
            
            # 3. Обновляем всех агентов
            for agent in self.agents.values():
                agent.update(delta_time)
            
            # 4. Проверка здоровья системы
            self._check_system_health()
            
            # Поддержание частоты цикла
            elapsed = time.time() - start_time
            sleep_time = max(0, period - elapsed)
            time.sleep(sleep_time)
    
    def update_system_state(self, delta_time: float):
        """
        Обновить состояние системы (для синхронного обновления).
        
        Args:
            delta_time: Время, прошедшее с последнего обновления
        """
        # Регистрируем агентов в системе восприятия
        self.perception_system.register_agents(self.agents)
        
        # Обновляем восприятие
        self.perception_system.update_perception()
        
        # Обновляем всех агентов
        for agent in self.agents.values():
            agent.update(delta_time)
    
    def _check_system_health(self):
        """Проверить здоровье системы."""
        # Проверка батарей агентов, статусов и т.д.
        for agent in self.agents.values():
            if agent.battery_level < 10:
                # Низкий заряд батареи
                pass
            if agent.status == "error":
                # Ошибка агента
                pass
    
    def get_system_status(self) -> Dict:
        """Получить статус всей системы."""
        return {
            "agents_count": len(self.agents),
            "agents_status": {agent_id: agent.get_status() for agent_id, agent in self.agents.items()},
            "is_running": self.is_running
        }

