"""Базовый абстрактный класс для всех агентов."""

from abc import ABC, abstractmethod
from queue import Queue, Empty
from datetime import datetime
from typing import Dict, Optional
import math

from models.position import Position
from communication.command import Command, CommandStatus


class Agent(ABC):
    """Базовый абстрактный класс для всех агентов-роботов."""
    
    def __init__(self, agent_id: str, initial_position: Position):
        """
        Инициализировать агента.
        
        Args:
            agent_id: Уникальный идентификатор агента
            initial_position: Начальная позиция агента
        """
        self.agent_id = agent_id
        self.position = initial_position
        self.status = "idle"  # idle, busy, error, charging
        self.command_queue: Queue[Command] = Queue()
        self.current_command: Optional[Command] = None
        self.orientation = 0.0  # Угол в радианах
        self.battery_level = 100.0
        self.last_update = datetime.now()
        self.speed = 1.0  # Скорость движения (единиц в секунду)
        self.angular_speed = 1.0  # Скорость поворота (радиан в секунду)
        # Состояние выполнения команд движения
        self._remaining_distance = 0.0  # Оставшееся расстояние для движения
        self._target_distance = 0.0  # Целевое расстояние (для сохранения знака)
        self._remaining_angle = 0.0  # Оставшийся угол для поворота
        self._target_angle = 0.0  # Целевой угол (для сохранения знака)
    
    @abstractmethod
    def execute_command(self, command: Command) -> Dict:
        """
        Выполнить команду. Должен быть реализован в подклассах.
        
        Args:
            command: Объект команды для выполнения
            
        Returns:
            dict: Результат выполнения команды
        """
        pass
    
    def update_status(self, position: Position, orientation: float, status: str):
        """
        Обновить статус агента на основе данных от системы восприятия.
        
        Args:
            position: Текущая позиция
            orientation: Текущая ориентация
            status: Текущий статус
        """
        self.position = position
        self.orientation = orientation
        self.status = status
        self.last_update = datetime.now()
    
    def add_command(self, command: Command):
        """Добавить команду в очередь."""
        if self.validate_command(command):
            self.command_queue.put(command)
    
    def get_next_command(self) -> Optional[Command]:
        """Получить следующую команду из очереди."""
        try:
            return self.command_queue.get_nowait()
        except Empty:
            return None
    
    def clear_command_queue(self):
        """Очистить очередь команд."""
        while not self.command_queue.empty():
            try:
                self.command_queue.get_nowait()
            except Empty:
                break
    
    def get_status(self) -> Dict:
        """Получить текущий статус агента в виде словаря."""
        return {
            "agent_id": self.agent_id,
            "position": self.position.to_dict(),
            "orientation": self.orientation,
            "status": self.status,
            "battery_level": self.battery_level,
            "queue_size": self.command_queue.qsize(),
            "current_command": self.current_command.to_dict() if self.current_command else None
        }
    
    def validate_command(self, command: Command) -> bool:
        """Проверить валидность команды для данного агента."""
        return command.validate() and command.target_agent_id == self.agent_id
    
    def move_forward(self, distance: float, delta_time: float) -> bool:
        """
        Движение вперед на указанное расстояние.
        
        Args:
            distance: Расстояние для движения (положительное - вперед)
            delta_time: Прошедшее время с последнего обновления (в секундах)
            
        Returns:
            bool: True если движение завершено, False если еще движется
        """
        # Инициализация при первом вызове команды
        if self._target_distance == 0:
            self._target_distance = distance
            self._remaining_distance = abs(distance)
        
        move_distance = self.speed * delta_time
        direction = 1.0 if self._target_distance >= 0 else -1.0
        
        if self._remaining_distance <= move_distance:
            # Движение завершено
            final_move = self._remaining_distance * direction
            self.position.x += math.cos(self.orientation) * final_move
            self.position.y += math.sin(self.orientation) * final_move
            self._remaining_distance = 0.0
            self._target_distance = 0.0
            return True
        
        # Продолжаем движение
        move = move_distance * direction
        self.position.x += math.cos(self.orientation) * move
        self.position.y += math.sin(self.orientation) * move
        self._remaining_distance -= move_distance
        
        return False
    
    def turn(self, angle: float, delta_time: float) -> bool:
        """
        Поворот на указанный угол.
        
        Args:
            angle: Угол поворота в радианах (положительный - против часовой, отрицательный - по часовой)
            delta_time: Прошедшее время с последнего обновления (в секундах)
            
        Returns:
            bool: True если поворот завершен, False если еще поворачивается
        """
        # Инициализация при первом вызове команды
        if self._target_angle == 0:
            self._target_angle = angle
            self._remaining_angle = abs(angle)
        
        turn_angle = self.angular_speed * delta_time
        direction = 1.0 if self._target_angle >= 0 else -1.0
        
        if self._remaining_angle <= turn_angle:
            # Поворот завершен
            final_turn = self._remaining_angle * direction
            self.orientation = (self.orientation + final_turn) % (2 * math.pi)
            self._remaining_angle = 0.0
            self._target_angle = 0.0
            return True
        
        # Продолжаем поворот
        turn = turn_angle * direction
        self.orientation = (self.orientation + turn) % (2 * math.pi)
        self._remaining_angle -= turn_angle
        
        return False
    
    def execute_move_command(self, command: Command, delta_time: float) -> Dict:
        """
        Выполнить команду движения (move_forward или turn).
        
        Args:
            command: Команда движения
            delta_time: Время, прошедшее с последнего обновления
            
        Returns:
            dict: Результат выполнения
        """
        if command.command_type == "move_forward":
            distance = command.parameters.get("distance", 0.0)
            completed = self.move_forward(distance, delta_time)
            if completed:
                self._remaining_distance = 0.0
            remaining = abs(self._remaining_distance)
            return {
                "success": True,
                "completed": completed,
                "message": f"Движение: {remaining:.2f}м осталось" if not completed else "Движение завершено"
            }
        
        elif command.command_type == "turn":
            angle = command.parameters.get("angle", 0.0)
            # Преобразуем градусы в радианы, если нужно
            if command.parameters.get("unit") == "degrees":
                angle = math.radians(angle)
            completed = self.turn(angle, delta_time)
            if completed:
                self._remaining_angle = 0.0
            remaining = abs(math.degrees(self._remaining_angle))
            return {
                "success": True,
                "completed": completed,
                "message": f"Поворот: {remaining:.1f}° осталось" if not completed else "Поворот завершен"
            }
        
        return {"success": False, "message": f"Неизвестная команда движения: {command.command_type}"}
    
    def update(self, delta_time: float):
        """
        Обновить состояние агента (вызывается каждый кадр симуляции).
        
        Args:
            delta_time: Время, прошедшее с последнего обновления
        """
        # Уменьшаем батарею при активности
        if self.status == "busy":
            self.battery_level = max(0, self.battery_level - 0.1 * delta_time)
        
        # Если нет текущей команды, берем следующую из очереди
        if self.current_command is None:
            self.current_command = self.get_next_command()
            # Сбрасываем счетчики при получении новой команды
            self._remaining_distance = 0.0
            self._target_distance = 0.0
            self._remaining_angle = 0.0
            self._target_angle = 0.0
        
        # Выполняем текущую команду
        if self.current_command is not None:
            self.status = "busy"
            
            # Проверяем, является ли это базовой командой движения
            if self.current_command.command_type in ["move_forward", "turn"]:
                result = self.execute_move_command(self.current_command, delta_time)
            else:
                result = self.execute_command(self.current_command)
            
            if result.get("success"):
                if result.get("completed", False):
                    self.current_command.status = CommandStatus.COMPLETED
                    self.current_command = None
                    self._remaining_distance = 0.0
                    self._target_distance = 0.0
                    self._remaining_angle = 0.0
                    self._target_angle = 0.0
                    if self.command_queue.empty():
                        self.status = "idle"
            else:
                # Команда не удалась
                self.current_command.status = CommandStatus.FAILED
                self.current_command = None
                self._remaining_distance = 0.0
                self._target_distance = 0.0
                self._remaining_angle = 0.0
                self._target_angle = 0.0
                if self.command_queue.empty():
                    self.status = "idle"

