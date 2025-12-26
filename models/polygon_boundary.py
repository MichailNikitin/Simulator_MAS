"""Класс для представления границ полигона."""

from typing import List, Dict
from .position import Position


class PolygonBoundary:
    """Представляет границы полигона в виде многоугольника."""
    
    def __init__(self, vertices: List[Position]):
        """
        Инициализировать границы полигона.
        
        Args:
            vertices: Список вершин многоугольника (минимум 3 точки)
        """
        if len(vertices) < 3:
            raise ValueError("Многоугольник должен иметь минимум 3 вершины")
        
        self.vertices = vertices
        self._calculate_bounds()
    
    def _calculate_bounds(self):
        """Вычислить границы (min/max координаты)."""
        if not self.vertices:
            return
        
        self.min_x = min(v.x for v in self.vertices)
        self.max_x = max(v.x for v in self.vertices)
        self.min_y = min(v.y for v in self.vertices)
        self.max_y = max(v.y for v in self.vertices)
    
    def contains(self, position: Position) -> bool:
        """
        Проверить, находится ли позиция внутри полигона.
        
        Использует алгоритм ray casting.
        
        Args:
            position: Позиция для проверки
            
        Returns:
            bool: True если позиция внутри полигона
        """
        x, y = position.x, position.y
        n = len(self.vertices)
        inside = False
        
        j = n - 1
        for i in range(n):
            xi, yi = self.vertices[i].x, self.vertices[i].y
            xj, yj = self.vertices[j].x, self.vertices[j].y
            
            intersect = ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi)
            if intersect:
                inside = not inside
            j = i
        
        return inside
    
    def get_bounds(self) -> Dict[str, float]:
        """Получить границы полигона."""
        return {
            "min_x": self.min_x,
            "max_x": self.max_x,
            "min_y": self.min_y,
            "max_y": self.max_y
        }
    
    def get_vertices_list(self) -> List[List[float]]:
        """Получить список вершин в виде списка [x, y]."""
        return [[v.x, v.y] for v in self.vertices]
    
    def __repr__(self) -> str:
        return f"PolygonBoundary(vertices={len(self.vertices)})"

