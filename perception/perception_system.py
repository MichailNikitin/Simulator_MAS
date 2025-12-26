"""Система восприятия и позиционирования роботов."""

from typing import Dict, Optional
from datetime import datetime
from models.polygon_boundary import PolygonBoundary
from models.robot_state import RobotState
from models.position import Position
from .camera_interface import CameraInterface


class PerceptionSystem:
    """Система восприятия для обработки данных камеры и отслеживания роботов."""
    
    def __init__(self, camera: CameraInterface, boundary: PolygonBoundary):
        """
        Инициализировать систему восприятия.
        
        Args:
            camera: Интерфейс камеры
            boundary: Границы полигона
        """
        self.camera = camera
        self.polygon_boundary = boundary
        self.robot_positions: Dict[str, RobotState] = {}
        self.detection_confidence_threshold = 0.7
        self.last_update: Optional[datetime] = None
        self._agents_reference: Dict = {}  # Ссылка на агентов для получения позиций
    
    def register_agents(self, agents: Dict):
        """
        Зарегистрировать агентов для отслеживания.
        
        Args:
            agents: Словарь агентов {agent_id: Agent}
        """
        self._agents_reference = agents
    
    def update_perception(self) -> Dict:
        """
        Обновить восприятие системы на основе данных от камеры/симуляции.
        
        Returns:
            dict: Статистика обновления
        """
        if not self.camera.is_active():
            return {"success": False, "message": "Камера неактивна"}
        
        detected_count = 0
        
        # В симуляции мы получаем позиции напрямую от агентов
        if self._agents_reference:
            for agent_id, agent in self._agents_reference.items():
                # Создаем или обновляем состояние робота
                if agent_id not in self.robot_positions:
                    self.robot_positions[agent_id] = RobotState(agent_id, agent.position)
                
                # Обновляем состояние
                self.robot_positions[agent_id].update(
                    Position(agent.position.x, agent.position.y, agent.position.z),
                    agent.orientation,
                    agent.status
                )
                detected_count += 1
        
        self.last_update = datetime.now()
        
        return {
            "success": True,
            "robots_detected": detected_count,
            "timestamp": self.last_update.isoformat()
        }
    
    def detect_robots(self) -> Dict[str, RobotState]:
        """
        Обнаружить роботов (в симуляции используется обновление восприятия).
        
        Returns:
            dict: Словарь состояний роботов
        """
        self.update_perception()
        return self.robot_positions.copy()
    
    def detect_boundary(self) -> PolygonBoundary:
        """
        Обнаружить границы полигона.
        
        Returns:
            PolygonBoundary: Границы полигона
        """
        return self.polygon_boundary
    
    def get_robot_state(self, agent_id: str) -> Optional[RobotState]:
        """
        Получить состояние конкретного робота.
        
        Args:
            agent_id: ID агента
            
        Returns:
            RobotState или None если робот не обнаружен
        """
        return self.robot_positions.get(agent_id)
    
    def get_all_robot_states(self) -> Dict[str, RobotState]:
        """
        Получить состояния всех обнаруженных роботов.
        
        Returns:
            dict: Словарь состояний роботов
        """
        return self.robot_positions.copy()
    
    def is_robot_visible(self, agent_id: str) -> bool:
        """
        Проверить, виден ли робот.
        
        Args:
            agent_id: ID агента
            
        Returns:
            bool: True если робот виден
        """
        return agent_id in self.robot_positions

