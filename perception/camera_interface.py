"""Интерфейс для работы с камерой (симуляция)."""

from typing import Optional, Dict
import numpy as np
from models.position import Position


class CameraInterface:
    """Интерфейс камеры для симуляции."""
    
    def __init__(self, camera_id: str, camera_position: Position, field_of_view: float = 120.0):
        """
        Инициализировать интерфейс камеры.
        
        Args:
            camera_id: ID камеры
            camera_position: Позиция камеры
            field_of_view: Угол обзора в градусах
        """
        self.camera_id = camera_id
        self.camera_position = camera_position
        self.field_of_view = field_of_view
        self.camera_angle = 0.0  # Угол поворота камеры
        self._is_active = True
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        Захватить кадр (в симуляции возвращает заглушку).
        
        Returns:
            np.ndarray: Кадр изображения (в симуляции возвращает None,
                       так как позиции берутся напрямую из симуляции)
        """
        # В реальной системе здесь был бы захват кадра с камеры
        # В симуляции мы получаем позиции напрямую, поэтому возвращаем None
        return None
    
    def get_camera_params(self) -> Dict:
        """Получить параметры камеры."""
        return {
            "camera_id": self.camera_id,
            "position": self.camera_position.to_dict(),
            "field_of_view": self.field_of_view,
            "angle": self.camera_angle
        }
    
    def calibrate(self):
        """Калибровать камеру."""
        # В симуляции калибровка не требуется
        pass
    
    def is_active(self) -> bool:
        """Проверить, активна ли камера."""
        return self._is_active
    
    def set_active(self, active: bool):
        """Установить активность камеры."""
        self._is_active = active

