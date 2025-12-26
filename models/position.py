"""Класс для представления позиции в 3D пространстве."""

from typing import Dict


class Position:
    """Представляет позицию в трехмерном пространстве."""
    
    def __init__(self, x: float, y: float, z: float = 0.0):
        """
        Инициализировать позицию.
        
        Args:
            x: Координата X
            y: Координата Y
            z: Координата Z (по умолчанию 0.0)
        """
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)
    
    def distance_to(self, other: 'Position') -> float:
        """
        Вычислить расстояние до другой позиции.
        
        Args:
            other: Другая позиция
            
        Returns:
            float: Расстояние между позициями
        """
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        return (dx**2 + dy**2 + dz**2) ** 0.5
    
    def to_dict(self) -> Dict[str, float]:
        """Преобразовать позицию в словарь."""
        return {"x": self.x, "y": self.y, "z": self.z}
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Position':
        """Создать позицию из словаря."""
        return cls(data["x"], data["y"], data.get("z", 0.0))
    
    def __str__(self) -> str:
        return f"Position(x={self.x:.2f}, y={self.y:.2f}, z={self.z:.2f})"
    
    def __repr__(self) -> str:
        return self.__str__()

