"""Автоматический планировщик задач для сбора щебня."""

import math
from typing import List, Dict
from models.position import Position
from communication.command import Command
from core.central_controller import CentralController


class AutoPlanner:
    """Автоматический планировщик задач для сбора щебня."""
    
    def __init__(self, controller: CentralController):
        """
        Инициализировать автоматический планировщик.
        
        Args:
            controller: Центральный контроллер
        """
        self.controller = controller
        # Зоны сбора щебня (стартовые позиции для сгребания)
        self.gravel_zones = [
            Position(10, 15),
            Position(25, 15),
            Position(40, 15),
        ]
        # Позиции куч (куда сгребается щебень)
        self.pile_positions = [
            Position(15, 25),
            Position(35, 25),
        ]
        # Позиции разгрузки (финальные точки для грузовиков)
        self.unload_positions = [
            Position(45, 35),
            Position(5, 35),
        ]
        self.current_zone_index = 0
        self.current_pile_index = 0
        self.current_unload_index = 0
    
    def plan_full_cycle(self) -> Dict[str, List[Command]]:
        """
        Спланировать полный цикл работы: сбор щебня -> кучи -> погрузка -> отвоз.
        
        Returns:
            dict: Словарь команд для каждого агента {agent_id: [commands]}
        """
        commands = {}
        
        # Получаем агентов
        agents = self.controller.get_all_agents()
        bulldozers = [a for a in agents.values() if a.__class__.__name__ == "Bulldozer"]
        loaders = [a for a in agents.values() if a.__class__.__name__ == "Loader"]
        trucks = [a for a in agents.values() if a.__class__.__name__ == "Truck"]
        
        # План для бульдозеров: сгребание щебня в кучи
        for i, bulldozer in enumerate(bulldozers):
            if i < len(self.gravel_zones):
                zone = self.gravel_zones[i]
                pile = self.pile_positions[i % len(self.pile_positions)]
                commands[bulldozer.agent_id] = self._plan_bulldozer_work(bulldozer, zone, pile)
        
        # План для погрузчиков: погрузка из куч
        for i, loader in enumerate(loaders):
            if i < len(self.pile_positions):
                pile = self.pile_positions[i]
                commands[loader.agent_id] = self._plan_loader_work(loader, pile)
        
        # План для грузовиков: транспортировка
        for i, truck in enumerate(trucks):
            if i < len(self.unload_positions):
                unload_pos = self.unload_positions[i]
                if i < len(self.pile_positions):
                    load_pos = self.pile_positions[i]
                else:
                    load_pos = self.pile_positions[0]
                commands[truck.agent_id] = self._plan_truck_work(truck, load_pos, unload_pos)
        
        return commands
    
    def _plan_bulldozer_work(self, bulldozer: 'Agent', zone: Position, pile: Position) -> List[Command]:
        """Спланировать работу бульдозера: движение к зоне -> сгребание -> движение к куче -> сгребание."""
        commands = []
        current_pos = bulldozer.position
        
        # Вычисляем путь к зоне сбора
        path_to_zone = self._calculate_path(current_pos, zone, bulldozer.orientation)
        commands.extend(path_to_zone)
        
        # Сгребание в зоне
        commands.append(Command("scrape", bulldozer.agent_id, {"material_type": "gravel"}))
        
        # Вычисляем путь к куче
        path_to_pile = self._calculate_path(zone, pile, bulldozer.orientation)
        commands.extend(path_to_pile)
        
        # Сгребание в кучу
        commands.append(Command("scrape", bulldozer.agent_id, {"material_type": "gravel"}))
        
        return commands
    
    def _plan_loader_work(self, loader: 'Agent', pile: Position) -> List[Command]:
        """Спланировать работу погрузчика: движение к куче -> загрузка."""
        commands = []
        current_pos = loader.position
        
        # Вычисляем путь к куче
        path_to_pile = self._calculate_path(current_pos, pile, loader.orientation)
        commands.extend(path_to_pile)
        
        # Загрузка из кучи
        commands.append(Command("load", loader.agent_id, {"amount": 10.0}))
        
        return commands
    
    def _plan_truck_work(self, truck: 'Agent', load_pos: Position, unload_pos: Position) -> List[Command]:
        """Спланировать работу грузовика: движение к месту загрузки -> загрузка -> движение к разгрузке -> разгрузка."""
        commands = []
        current_pos = truck.position
        
        # Вычисляем путь к месту загрузки
        path_to_load = self._calculate_path(current_pos, load_pos, truck.orientation)
        commands.extend(path_to_load)
        
        # Загрузка
        commands.append(Command("transport_load", truck.agent_id, {
            "amount": 50.0,
            "material_type": "gravel"
        }))
        
        # Вычисляем путь к месту разгрузки
        path_to_unload = self._calculate_path(load_pos, unload_pos, truck.orientation)
        commands.extend(path_to_unload)
        
        # Разгрузка
        commands.append(Command("transport_unload", truck.agent_id, {}))
        
        return commands
    
    def _calculate_path(self, start: Position, end: Position, current_angle: float) -> List[Command]:
        """
        Вычислить путь между двумя точками как последовательность команд движения.
        
        Args:
            start: Начальная позиция
            end: Конечная позиция
            current_angle: Текущий угол ориентации (в радианах)
            
        Returns:
            list: Список команд движения (turn, move_forward)
        """
        commands = []
        
        # Вычисляем расстояние и требуемый угол
        dx = end.x - start.x
        dy = end.y - start.y
        distance = math.sqrt(dx**2 + dy**2)
        target_angle = math.atan2(dy, dx)
        
        # Нормализуем углы в диапазон [0, 2π]
        current_angle = current_angle % (2 * math.pi)
        target_angle = target_angle % (2 * math.pi)
        
        # Вычисляем минимальный угол поворота
        angle_diff = target_angle - current_angle
        if angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        elif angle_diff < -math.pi:
            angle_diff += 2 * math.pi
        
        # Добавляем команду поворота, если нужна
        if abs(angle_diff) > 0.1:  # Порог точности
            # agent_id будет установлен позже
            commands.append(Command("turn", "placeholder", {"angle": angle_diff, "unit": "radians"}))
        
        # Добавляем команду движения вперед
        if distance > 0.1:  # Порог точности
            commands.append(Command("move_forward", "placeholder", {"distance": distance}))
        
        return commands
    
    def apply_commands_to_agents(self, commands_dict: Dict[str, List[Command]]):
        """
        Применить команды к агентам.
        
        Args:
            commands_dict: Словарь команд для каждого агента
        """
        for agent_id, commands in commands_dict.items():
            agent = self.controller.get_agent(agent_id)
            if agent:
                # Заменяем placeholder target_agent_id на реальный
                for cmd in commands:
                    if cmd.target_agent_id == "placeholder":
                        cmd.target_agent_id = agent_id
                    agent.add_command(cmd)

