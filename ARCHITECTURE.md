# Архитектура Централизованной Мультиагентной Системы (MAS) для Управления Роботами на Рудообогатительном Полигоне

## 1. UML-диаграмма классов

### 1.1. Диаграмма в формате PlantUML

```plantuml
@startuml
skinparam classAttributeIconSize 0

' Базовые классы данных
class Position {
    + float x
    + float y
    + float z
    + __init__(x: float, y: float, z: float)
    + distance_to(other: Position) -> float
    + __str__() -> str
}

class Command {
    + str command_type
    + dict parameters
    + str target_agent_id
    + datetime timestamp
    + int priority
    + __init__(command_type: str, parameters: dict, target_agent_id: str)
    + validate() -> bool
    + to_dict() -> dict
}

class PolygonBoundary {
    + list[Position] vertices
    + float min_x
    + float max_x
    + float min_y
    + float max_y
    + __init__(vertices: list[Position])
    + contains(position: Position) -> bool
    + get_bounds() -> dict
}

class RobotState {
    + str agent_id
    + Position position
    + float orientation
    + str status
    + float battery_level
    + dict metadata
    + __init__(agent_id: str, position: Position)
    + update(position: Position, orientation: float, status: str)
    + to_dict() -> dict
}

' Базовый класс агента
abstract class Agent {
    # str agent_id
    # Position position
    # str status
    # Queue[Command] command_queue
    # dict current_command
    # float orientation
    # float battery_level
    # datetime last_update
    + __init__(agent_id: str, initial_position: Position)
    + {abstract} execute_command(command: Command) -> dict
    + update_status(position: Position, orientation: float, status: str)
    + add_command(command: Command)
    + get_status() -> dict
    + get_next_command() -> Command
    + clear_command_queue()
    # validate_command(command: Command) -> bool
}

' Специализированные классы роботов
class Bulldozer {
    + float blade_height
    + float blade_angle
    + __init__(agent_id: str, initial_position: Position)
    + execute_command(command: Command) -> dict
    + scrape_material(target_position: Position, material_type: str) -> dict
    + adjust_blade(height: float, angle: float)
    + get_operational_params() -> dict
}

class Loader {
    + float bucket_capacity
    + float bucket_angle
    + float current_load
    + __init__(agent_id: str, initial_position: Position)
    + execute_command(command: Command) -> dict
    + load_material(source_position: Position, amount: float) -> dict
    + unload_material(target_position: Position) -> dict
    + adjust_bucket(angle: float)
    + get_operational_params() -> dict
}

class Truck {
    + float cargo_capacity
    + float current_cargo
    + str cargo_type
    + Position destination
    + __init__(agent_id: str, initial_position: Position)
    + execute_command(command: Command) -> dict
    + transport_material(destination: Position, material_type: str, amount: float) -> dict
    + load_from_loader(loader_id: str, amount: float) -> dict
    + unload_at_destination() -> dict
    + get_operational_params() -> dict
}

' Система восприятия
class PerceptionSystem {
    - CameraInterface camera
    - dict robot_positions
    - PolygonBoundary polygon_boundary
    - float detection_confidence_threshold
    - datetime last_update
    + __init__(camera: CameraInterface, boundary: PolygonBoundary)
    + update_perception() -> dict
    + detect_robots() -> dict[str, RobotState]
    + detect_boundary() -> PolygonBoundary
    + get_robot_state(agent_id: str) -> RobotState
    + get_all_robot_states() -> dict[str, RobotState]
    + is_robot_visible(agent_id: str) -> bool
    - process_camera_frame(frame: np.ndarray) -> dict
    - identify_robot_type(robot_data: dict) -> str
}

class CameraInterface {
    + str camera_id
    + float field_of_view
    + Position camera_position
    + float camera_angle
    + capture_frame() -> np.ndarray
    + get_camera_params() -> dict
    + calibrate()
    + is_active() -> bool
}

' Центральный контроллер
class CentralController {
    - dict[str, Agent] agents
    - PerceptionSystem perception_system
    - VisualizationSystem visualization_system
    - CommandDispatcher command_dispatcher
    - TaskPlanner task_planner
    - float control_loop_frequency
    - bool is_running
    - Thread control_thread
    + __init__(perception: PerceptionSystem, visualization: VisualizationSystem)
    + register_agent(agent: Agent)
    + unregister_agent(agent_id: str)
    + start_control_loop()
    + stop_control_loop()
    + get_agent(agent_id: str) -> Agent
    + get_all_agents() -> dict[str, Agent]
    + send_command_to_agent(agent_id: str, command: Command)
    + update_system_state()
    - control_loop()
    - synchronize_perception_data()
    - dispatch_commands()
    - check_system_health()
}

' Система визуализации
class VisualizationSystem {
    - CentralController controller
    - matplotlib.figure.Figure figure
    - matplotlib.axes.Axes axes
    - dict visualization_config
    - bool real_time_update
    + __init__(controller: CentralController, config: dict)
    + render_frame()
    + update_visualization()
    + draw_polygon_boundary(boundary: PolygonBoundary)
    + draw_agent(agent: Agent, state: RobotState)
    + draw_legend()
    + save_frame(filename: str)
    + start_real_time_visualization(fps: float)
    + stop_real_time_visualization()
    - get_agent_color(agent_type: str) -> str
    - get_agent_icon(agent_type: str) -> str
}

' Вспомогательные классы
class CommandDispatcher {
    - CentralController controller
    - dict command_priorities
    + __init__(controller: CentralController)
    + dispatch_command(command: Command) -> bool
    + dispatch_batch(commands: list[Command]) -> dict
    + validate_command(command: Command) -> bool
    - prioritize_command(command: Command) -> int
}

class TaskPlanner {
    - CentralController controller
    - list tasks_queue
    + __init__(controller: CentralController)
    + plan_task(task_description: dict) -> list[Command]
    + optimize_task_sequence(tasks: list[dict]) -> list[dict]
    + assign_task_to_agent(task: dict, agent_id: str) -> bool
    - find_best_agent(task: dict) -> str
    - check_agent_availability(agent_id: str) -> bool
}

' Отношения наследования
Agent <|-- Bulldozer
Agent <|-- Loader
Agent <|-- Truck

' Ассоциации
CentralController "1" *-- "many" Agent : управляет
CentralController "1" --> "1" PerceptionSystem : использует
CentralController "1" --> "1" VisualizationSystem : использует
CentralController "1" --> "1" CommandDispatcher : содержит
CentralController "1" --> "1" TaskPlanner : содержит

PerceptionSystem "1" --> "1" CameraInterface : использует
PerceptionSystem "1" --> "1" PolygonBoundary : отслеживает
PerceptionSystem "many" --> "1" RobotState : создает

VisualizationSystem "1" --> "1" CentralController : визуализирует

Agent "1" --> "many" Command : обрабатывает
CommandDispatcher "1" --> "many" Command : диспетчеризирует
TaskPlanner "1" --> "many" Command : создает

Agent "1" --> "1" Position : имеет
RobotState "1" --> "1" Position : содержит
PolygonBoundary "many" --> "1" Position : состоит из

@enduml
```

### 1.2. Описание ключевых связей и кардинальности

**Центральный Контроллер (CentralController):**
- Управляет множеством агентов (1 ко многим): контроллер содержит словарь всех зарегистрированных агентов
- Использует одну систему восприятия (1 к 1): получает данные о позициях роботов
- Использует одну систему визуализации (1 к 1): обновляет отображение для оператора
- Содержит один диспетчер команд (1 к 1): управляет распределением команд
- Содержит один планировщик задач (1 к 1): планирует операции

**Агенты (Agent):**
- Каждый агент имеет очередь команд (1 ко многим): команды добавляются в очередь
- Каждый агент имеет позицию (1 к 1): текущее местоположение
- Наследование: Bulldozer, Loader, Truck наследуются от базового Agent

**Система Восприятия (PerceptionSystem):**
- Использует одну камеру (1 к 1): получает видеопоток
- Создает состояния для каждого обнаруженного робота (1 ко многим): отслеживает позиции всех роботов
- Отслеживает границы полигона (1 к 1): хранит информацию о границах рабочей зоны

## 2. Архитектура программы на Python

### 2.1. Модульная организация

```
simulator_mas/
├── core/
│   ├── __init__.py
│   ├── central_controller.py      # Центральный контроллер системы
│   ├── command_dispatcher.py      # Диспетчер команд
│   └── task_planner.py            # Планировщик задач
│
├── agents/
│   ├── __init__.py
│   ├── base_agent.py              # Базовый абстрактный класс Agent
│   ├── bulldozer.py               # Класс Бульдозера
│   ├── loader.py                  # Класс Погрузчика
│   └── truck.py                   # Класс Грузовика
│
├── perception/
│   ├── __init__.py
│   ├── perception_system.py       # Основная система восприятия
│   ├── camera_interface.py        # Интерфейс работы с камерой
│   └── robot_detector.py          # Модуль детектирования роботов
│
├── visualization/
│   ├── __init__.py
│   ├── visualization_system.py    # Система визуализации
│   └── renderer.py                # Модуль отрисовки
│
├── communication/
│   ├── __init__.py
│   ├── command.py                 # Структура команды
│   └── protocol.py                # Протокол обмена данными
│
├── models/
│   ├── __init__.py
│   ├── position.py                # Класс позиции
│   ├── robot_state.py             # Состояние робота
│   └── polygon_boundary.py        # Границы полигона
│
├── simulation/
│   ├── __init__.py
│   ├── simulator.py               # Заготовка для симулятора
│   └── physics_engine.py          # Физический движок (заглушка)
│
├── config/
│   ├── __init__.py
│   └── settings.py                # Конфигурационные параметры
│
├── utils/
│   ├── __init__.py
│   └── logger.py                  # Логирование
│
├── main.py                        # Точка входа в программу
└── requirements.txt               # Зависимости проекта
```

### 2.2. Взаимодействие компонентов

#### 2.2.1. Поток данных от камеры к контроллеру

```
Камера → CameraInterface → PerceptionSystem → CentralController
                                      ↓
                              RobotState (для каждого робота)
```

**Описание потока:**

1. **CameraInterface** получает кадр от камеры методом `capture_frame()`
2. **PerceptionSystem** периодически вызывает `update_perception()`, который:
   - Получает новый кадр от камеры
   - Обрабатывает кадр методом `process_camera_frame()` для детектирования роботов
   - Определяет тип робота методом `identify_robot_type()`
   - Создает/обновляет объекты `RobotState` для каждого обнаруженного робота
3. **CentralController** в цикле управления вызывает `synchronize_perception_data()`:
   - Получает актуальные состояния всех роботов из PerceptionSystem
   - Обновляет позиции и статусы соответствующих агентов через `agent.update_status()`

#### 2.2.2. Механизм формирования и отправки команд

**Структура команды (словарь):**
```python
command_dict = {
    "command_type": "scrape_material",  # Тип команды
    "target_agent_id": "bulldozer_01",  # ID целевого агента
    "parameters": {                      # Параметры команды
        "target_position": {"x": 10.5, "y": 20.3, "z": 0.0},
        "material_type": "ore",
        "intensity": 0.8
    },
    "timestamp": "2024-01-15T10:30:00",
    "priority": 5  # Приоритет (1-10)
}
```

**Процесс отправки команды:**

1. **TaskPlanner** создает последовательность команд для задачи через `plan_task()`
2. **CommandDispatcher** валидирует команду через `validate_command()`
3. **CentralController** отправляет команду агенту:
   - Получает агента по ID: `agent = self.get_agent(agent_id)`
   - Создает объект `Command` из словаря
   - Добавляет команду в очередь агента: `agent.add_command(command)`
4. **Agent** в следующей итерации цикла выполнения:
   - Получает следующую команду: `command = self.get_next_command()`
   - Выполняет команду: `result = self.execute_command(command)`
   - Обновляет свой статус на основе результата

#### 2.2.3. Координация действий гетерогенных агентов

**Центральный контроллер координирует агентов следующим образом:**

1. **Синхронизация состояния:**
   - В каждом цикле управления (например, 10 Гц) контроллер получает актуальные позиции всех агентов от PerceptionSystem
   - Обновляет внутреннее состояние каждого агента

2. **Планирование координированных операций:**
   - TaskPlanner анализирует текущие задачи
   - Определяет зависимости между задачами (например, грузовик должен ждать загрузки от погрузчика)
   - Создает последовательность команд с учетом временных ограничений

3. **Управление очередями команд:**
   - CommandDispatcher приоритизирует команды
   - Учитывает текущую загрузку агентов
   - Избегает конфликтов (например, два бульдозера не работают в одной точке)

4. **Мониторинг выполнения:**
   - Контроллер отслеживает статусы выполнения команд
   - При сбоях переназначает задачи другим агентам

#### 2.2.4. Обновление визуализации

**Механизм обновления:**

1. **CentralController** после каждого цикла управления вызывает `visualization_system.update_visualization()`

2. **VisualizationSystem** в методе `update_visualization()`:
   - Получает актуальные состояния всех агентов через `controller.get_all_agents()`
   - Получает границы полигона через `perception_system.polygon_boundary`
   - Вызывает `render_frame()` для отрисовки:
     - Очищает текущий кадр
     - Отрисовывает границы полигона: `draw_polygon_boundary()`
     - Для каждого агента отрисовывает его состояние: `draw_agent()`
     - Добавляет легенду и информацию о состоянии системы

3. **Режим реального времени:**
   - VisualizationSystem запускает отдельный поток для обновления визуализации
   - Обновление происходит с заданной частотой (например, 30 FPS)

### 2.3. Ключевые интерфейсы классов

#### 2.3.1. Базовый класс Agent

```python
from abc import ABC, abstractmethod
from queue import Queue
from models.position import Position
from communication.command import Command

class Agent(ABC):
    """Базовый абстрактный класс для всех агентов-роботов."""
    
    def __init__(self, agent_id: str, initial_position: Position):
        self.agent_id = agent_id
        self.position = initial_position
        self.status = "idle"  # idle, busy, error, charging
        self.command_queue = Queue()
        self.current_command = None
        self.orientation = 0.0
        self.battery_level = 100.0
        self.last_update = None
    
    @abstractmethod
    def execute_command(self, command: Command) -> dict:
        """
        Выполнить команду. Должен быть реализован в подклассах.
        
        Args:
            command: Объект команды для выполнения
            
        Returns:
            dict: Результат выполнения команды с ключами:
                - success: bool
                - message: str
                - data: dict (дополнительные данные)
        """
        pass
    
    def update_status(self, position: Position, orientation: float, status: str):
        """Обновить статус агента на основе данных от системы восприятия."""
        self.position = position
        self.orientation = orientation
        self.status = status
        self.last_update = datetime.now()
    
    def add_command(self, command: Command):
        """Добавить команду в очередь."""
        if self.validate_command(command):
            self.command_queue.put(command)
    
    def get_next_command(self) -> Command:
        """Получить следующую команду из очереди."""
        if not self.command_queue.empty():
            return self.command_queue.get()
        return None
    
    def get_status(self) -> dict:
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
        # Базовая проверка
        return command.validate() and command.target_agent_id == self.agent_id
```

#### 2.3.2. CentralController

```python
from threading import Thread
from typing import Dict
from agents.base_agent import Agent
from perception.perception_system import PerceptionSystem
from visualization.visualization_system import VisualizationSystem
from communication.command import Command

class CentralController:
    """Центральный контроллер всей мультиагентной системы."""
    
    def __init__(self, perception: PerceptionSystem, visualization: VisualizationSystem):
        self.agents: Dict[str, Agent] = {}
        self.perception_system = perception
        self.visualization_system = visualization
        self.command_dispatcher = CommandDispatcher(self)
        self.task_planner = TaskPlanner(self)
        self.control_loop_frequency = 10.0  # Гц
        self.is_running = False
        self.control_thread = None
    
    def register_agent(self, agent: Agent):
        """Зарегистрировать агента в системе."""
        self.agents[agent.agent_id] = agent
    
    def get_agent(self, agent_id: str) -> Agent:
        """Получить агента по ID."""
        return self.agents.get(agent_id)
    
    def send_command_to_agent(self, agent_id: str, command: Command):
        """Отправить команду конкретному агенту."""
        agent = self.get_agent(agent_id)
        if agent:
            agent.add_command(command)
            return True
        return False
    
    def start_control_loop(self):
        """Запустить основной цикл управления."""
        if not self.is_running:
            self.is_running = True
            self.control_thread = Thread(target=self._control_loop, daemon=True)
            self.control_thread.start()
    
    def _control_loop(self):
        """Основной цикл управления системой."""
        import time
        period = 1.0 / self.control_loop_frequency
        
        while self.is_running:
            start_time = time.time()
            
            # 1. Синхронизация данных восприятия
            self._synchronize_perception_data()
            
            # 2. Диспетчеризация команд
            self._dispatch_commands()
            
            # 3. Обновление визуализации
            self.visualization_system.update_visualization()
            
            # 4. Проверка здоровья системы
            self._check_system_health()
            
            # Поддержание частоты цикла
            elapsed = time.time() - start_time
            sleep_time = max(0, period - elapsed)
            time.sleep(sleep_time)
    
    def _synchronize_perception_data(self):
        """Синхронизировать данные от системы восприятия с агентами."""
        # Обновить восприятие
        self.perception_system.update_perception()
        
        # Получить все состояния роботов
        robot_states = self.perception_system.get_all_robot_states()
        
        # Обновить состояние каждого агента
        for agent_id, robot_state in robot_states.items():
            agent = self.get_agent(agent_id)
            if agent:
                agent.update_status(
                    robot_state.position,
                    robot_state.orientation,
                    robot_state.status
                )
```

#### 2.3.3. PerceptionSystem

```python
from typing import Dict
import numpy as np
from perception.camera_interface import CameraInterface
from models.polygon_boundary import PolygonBoundary
from models.robot_state import RobotState

class PerceptionSystem:
    """Система восприятия и позиционирования роботов."""
    
    def __init__(self, camera: CameraInterface, boundary: PolygonBoundary):
        self.camera = camera
        self.polygon_boundary = boundary
        self.robot_positions: Dict[str, RobotState] = {}
        self.detection_confidence_threshold = 0.7
        self.last_update = None
    
    def update_perception(self) -> dict:
        """
        Обновить восприятие системы на основе данных камеры.
        
        Returns:
            dict: Статистика обновления (количество обнаруженных роботов и т.д.)
        """
        # Получить кадр от камеры
        frame = self.camera.capture_frame()
        
        if frame is None:
            return {"success": False, "message": "Не удалось получить кадр"}
        
        # Обработать кадр
        detection_results = self._process_camera_frame(frame)
        
        # Обновить состояния роботов
        detected_robots = detection_results.get("robots", [])
        for robot_data in detected_robots:
            agent_id = robot_data["agent_id"]
            position = Position(
                robot_data["position"]["x"],
                robot_data["position"]["y"],
                robot_data["position"]["z"]
            )
            
            # Создать или обновить состояние робота
            if agent_id not in self.robot_positions:
                self.robot_positions[agent_id] = RobotState(agent_id, position)
            
            self.robot_positions[agent_id].update(
                position,
                robot_data.get("orientation", 0.0),
                robot_data.get("status", "active")
            )
        
        # Обновить границы полигона (если требуется)
        if "boundary" in detection_results:
            self.polygon_boundary = PolygonBoundary(detection_results["boundary"])
        
        self.last_update = datetime.now()
        return {
            "success": True,
            "robots_detected": len(detected_robots),
            "timestamp": self.last_update
        }
    
    def get_robot_state(self, agent_id: str) -> RobotState:
        """Получить состояние конкретного робота."""
        return self.robot_positions.get(agent_id)
    
    def get_all_robot_states(self) -> Dict[str, RobotState]:
        """Получить состояния всех обнаруженных роботов."""
        return self.robot_positions.copy()
```

### 2.4. Масштабируемость архитектуры

#### 2.4.1. Добавление новых типов роботов

**Механизм расширения:**

1. **Создание нового класса робота:**
   - Наследование от базового класса `Agent`
   - Реализация абстрактного метода `execute_command()`
   - Добавление специфичных методов для данного типа робота

2. **Регистрация в системе:**
   - Новый робот создается экземпляром своего класса
   - Регистрируется в CentralController через `register_agent()`
   - Автоматически становится доступным для получения команд

3. **Интеграция с системой восприятия:**
   - PerceptionSystem автоматически распознает новый тип через `identify_robot_type()`
   - Добавляется поддержка нового типа в методе идентификации

**Пример добавления нового типа "Экскаватор":**

```python
from agents.base_agent import Agent
from communication.command import Command

class Excavator(Agent):
    """Класс экскаватора."""
    
    def __init__(self, agent_id: str, initial_position: Position):
        super().__init__(agent_id, initial_position)
        self.bucket_capacity = 5.0
        self.arm_angle = 0.0
    
    def execute_command(self, command: Command) -> dict:
        """Выполнить команду экскаватора."""
        if command.command_type == "excavate":
            return self.excavate_material(command.parameters)
        elif command.command_type == "dump":
            return self.dump_material(command.parameters)
        else:
            return {"success": False, "message": f"Неизвестная команда: {command.command_type}"}
    
    def excavate_material(self, parameters: dict) -> dict:
        # Логика копания
        pass
```

#### 2.4.2. Обработка увеличения количества агентов

**Масштабируемые механизмы:**

1. **Эффективное хранение агентов:**
   - Использование словаря `Dict[str, Agent]` для O(1) доступа
   - Агенты хранятся независимо, что позволяет добавлять их без реструктуризации

2. **Асинхронная обработка:**
   - Центральный контроллер использует многопоточность для параллельной обработки
   - Каждый агент обрабатывает команды независимо

3. **Оптимизация системы восприятия:**
   - PerceptionSystem может использовать батч-обработку кадров
   - Параллельное детектирование роботов на разных участках кадра

4. **Масштабируемая визуализация:**
   - Уровни детализации (LOD): близкие роботы отрисовываются детально, дальние упрощенно
   - Группировка агентов одного типа для оптимизации отрисовки

## 3. Рекомендации по применению шаблонов проектирования

### 3.1. Шаблон 1: Observer (Наблюдатель)

**Название шаблона:** Observer (Наблюдатель)

**Место применения:**
- **PerceptionSystem → CentralController**: система восприятия уведомляет контроллер об изменении позиций роботов
- **CentralController → VisualizationSystem**: контроллер уведомляет систему визуализации об изменениях состояния системы
- **Agent → CentralController**: агенты уведомляют контроллер об изменении статуса выполнения команд

**Обоснование рентабельности:**

1. **Проблема, которую решает:**
   - Децентрализованное управление обновлениями: без Observer каждому компоненту пришлось бы периодически опрашивать другие компоненты, что приводит к избыточным проверкам и задержкам
   - Слабая связанность: компоненты не должны знать друг о друге напрямую

2. **Улучшения:**
   - **Реактивность**: система немедленно реагирует на изменения вместо периодического опроса
   - **Производительность**: исключаются избыточные проверки состояния
   - **Масштабируемость**: легко добавлять новых наблюдателей (например, систему логирования, систему анализа производительности) без изменения наблюдаемых объектов

3. **Выгоды для централизованной системы:**
   - Центральный контроллер получает мгновенные уведомления о изменениях позиций роботов от PerceptionSystem
   - Визуализация обновляется только при реальных изменениях, а не в каждом цикле
   - Агенты могут асинхронно сообщать о завершении команд, не блокируя основной поток

**Пример реализации:**

```python
from abc import ABC, abstractmethod
from typing import List

class Observable:
    """Базовый класс для наблюдаемых объектов."""
    
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: 'Observer'):
        """Подписать наблюдателя на уведомления."""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: 'Observer'):
        """Отписать наблюдателя."""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event: str, data: dict):
        """Уведомить всех наблюдателей о событии."""
        for observer in self._observers:
            observer.update(self, event, data)

class Observer(ABC):
    """Абстрактный класс наблюдателя."""
    
    @abstractmethod
    def update(self, observable: Observable, event: str, data: dict):
        """Обработать уведомление от наблюдаемого объекта."""
        pass

# Применение в PerceptionSystem
class PerceptionSystem(Observable):
    def update_perception(self) -> dict:
        # ... логика обновления восприятия ...
        
        # Уведомить наблюдателей об изменениях
        changes = self._detect_changes()
        if changes:
            self.notify("robot_positions_updated", {
                "updated_robots": list(changes.keys()),
                "timestamp": datetime.now()
            })
        
        return result

# Применение в CentralController
class CentralController(Observer):
    def __init__(self, perception: PerceptionSystem, visualization: VisualizationSystem):
        # ... инициализация ...
        perception.attach(self)  # Подписаться на уведомления
    
    def update(self, observable: Observable, event: str, data: dict):
        """Обработать уведомление от PerceptionSystem."""
        if event == "robot_positions_updated":
            self._synchronize_perception_data()
            # Уведомить визуализацию
            self.visualization_system.update_visualization()
```

---

### 3.2. Шаблон 2: Strategy (Стратегия)

**Название шаблона:** Strategy (Стратегия)

**Место применения:**
- **CommandDispatcher**: выбор стратегии приоритизации команд (по времени, по важности, по близости агента)
- **TaskPlanner**: выбор стратегии планирования задач (жадный алгоритм, оптимальное планирование, динамическое переназначение)
- **Agent.execute_command()**: выполнение различных типов команд через стратегии (каждая команда имеет свою стратегию выполнения)

**Обоснование рентабельности:**

1. **Проблема, которую решает:**
   - Необходимость гибкого изменения алгоритмов планирования и диспетчеризации без изменения основной логики
   - Разные сценарии работы требуют разных стратегий (например, приоритет скорости vs приоритет экономии энергии)

2. **Улучшения:**
   - **Гибкость**: можно менять стратегии во время выполнения (например, переключаться с быстрого планирования на оптимальное при изменении условий)
   - **Расширяемость**: легко добавлять новые стратегии без модификации существующего кода
   - **Тестируемость**: каждую стратегию можно тестировать изолированно

3. **Выгоды для централизованной системы:**
   - Оператор может выбирать стратегию планирования в зависимости от приоритетов (максимальная производительность, минимальное потребление энергии, равномерная загрузка)
   - Система может автоматически переключаться между стратегиями при изменении условий (например, при выходе из строя нескольких агентов переключиться на стратегию отказоустойчивости)
   - Разные типы команд (scrape, load, transport) могут иметь свои стратегии выполнения, что упрощает добавление новых типов операций

**Пример реализации:**

```python
from abc import ABC, abstractmethod
from typing import List
from communication.command import Command

class CommandPrioritizationStrategy(ABC):
    """Абстрактная стратегия приоритизации команд."""
    
    @abstractmethod
    def prioritize(self, commands: List[Command]) -> List[Command]:
        """Отсортировать команды по приоритету."""
        pass

class TimeBasedPrioritization(CommandPrioritizationStrategy):
    """Стратегия: приоритет по времени создания команды (FIFO)."""
    
    def prioritize(self, commands: List[Command]) -> List[Command]:
        return sorted(commands, key=lambda c: c.timestamp)

class PriorityBasedPrioritization(CommandPrioritizationStrategy):
    """Стратегия: приоритет по уровню важности команды."""
    
    def prioritize(self, commands: List[Command]) -> List[Command]:
        return sorted(commands, key=lambda c: c.priority, reverse=True)

class ProximityBasedPrioritization(CommandPrioritizationStrategy):
    """Стратегия: приоритет по близости агента к цели."""
    
    def __init__(self, controller: CentralController):
        self.controller = controller
    
    def prioritize(self, commands: List[Command]) -> List[Command]:
        def get_distance(command: Command) -> float:
            agent = self.controller.get_agent(command.target_agent_id)
            if agent and 'target_position' in command.parameters:
                target_pos = Position.from_dict(command.parameters['target_position'])
                return agent.position.distance_to(target_pos)
            return float('inf')
        
        return sorted(commands, key=get_distance)

class CommandDispatcher:
    """Диспетчер команд с поддержкой различных стратегий приоритизации."""
    
    def __init__(self, controller: CentralController):
        self.controller = controller
        self.prioritization_strategy: CommandPrioritizationStrategy = PriorityBasedPrioritization()
    
    def set_prioritization_strategy(self, strategy: CommandPrioritizationStrategy):
        """Изменить стратегию приоритизации."""
        self.prioritization_strategy = strategy
    
    def dispatch_batch(self, commands: List[Command]) -> dict:
        """Диспетчеризировать пакет команд с учетом текущей стратегии."""
        # Применить стратегию приоритизации
        prioritized_commands = self.prioritization_strategy.prioritize(commands)
        
        results = {}
        for command in prioritized_commands:
            success = self.dispatch_command(command)
            results[command.target_agent_id] = success
        
        return results
```

---

### 3.3. Шаблон 3: Command (Команда)

**Название шаблона:** Command (Команда)

**Место применения:**
- **Команды агентам**: инкапсуляция запросов на выполнение операций в объекты Command
- **Очередь команд**: команды могут быть сохранены, отменены, повторены
- **Макрокоманды**: группировка нескольких команд для выполнения сложных операций

**Обоснование рентабельности:**

1. **Проблема, которую решает:**
   - Параметризация запросов: возможность передавать запросы как объекты, сохранять их в очереди, логировать
   - Отмена операций: возможность отменить команду до или во время выполнения
   - История операций: отслеживание выполненных команд для анализа и отладки

2. **Улучшения:**
   - **Гибкость**: команды можно комбинировать в макрокоманды, откладывать выполнение, ставить в очередь
   - **Отказоустойчивость**: возможность отката команд при сбоях
   - **Аудит**: полная история команд для анализа работы системы

3. **Выгоды для централизованной системы:**
   - Оператор может отменить команду, если заметил ошибку в планировании
   - Система может автоматически повторить неудачно выполненную команду
   - Сложные операции (например, "загрузить материал из точки A и доставить в точку B") инкапсулируются в макрокоманды, упрощая планирование
   - История команд позволяет анализировать производительность и находить узкие места

**Пример реализации:**

```python
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum

class CommandStatus(Enum):
    PENDING = "pending"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class Command(ABC):
    """Абстрактный базовый класс команды."""
    
    def __init__(self, target_agent_id: str, parameters: dict):
        self.target_agent_id = target_agent_id
        self.parameters = parameters
        self.timestamp = datetime.now()
        self.priority = 5  # По умолчанию средний приоритет
        self.status = CommandStatus.PENDING
        self.result = None
        self.error_message = None
    
    @abstractmethod
    def execute(self, agent: 'Agent') -> dict:
        """
        Выполнить команду.
        
        Args:
            agent: Агент, который должен выполнить команду
            
        Returns:
            dict: Результат выполнения
        """
        pass
    
    def cancel(self):
        """Отменить команду."""
        if self.status == CommandStatus.PENDING:
            self.status = CommandStatus.CANCELLED
    
    def undo(self, agent: 'Agent') -> dict:
        """
        Откатить выполнение команды (если поддерживается).
        
        Args:
            agent: Агент, который выполнял команду
            
        Returns:
            dict: Результат отката
        """
        # Базовая реализация - можно переопределить в подклассах
        return {"success": False, "message": "Откат не поддерживается для данной команды"}
    
    def to_dict(self) -> dict:
        """Преобразовать команду в словарь для сериализации."""
        return {
            "command_type": self.__class__.__name__,
            "target_agent_id": self.target_agent_id,
            "parameters": self.parameters,
            "timestamp": self.timestamp.isoformat(),
            "priority": self.priority,
            "status": self.status.value
        }

class ScrapeMaterialCommand(Command):
    """Команда для бульдозера: сгребать материал."""
    
    def execute(self, agent: 'Agent') -> dict:
        if not isinstance(agent, Bulldozer):
            return {"success": False, "message": "Команда предназначена только для бульдозера"}
        
        self.status = CommandStatus.EXECUTING
        try:
            target_pos = Position.from_dict(self.parameters["target_position"])
            material_type = self.parameters.get("material_type", "ore")
            
            result = agent.scrape_material(target_pos, material_type)
            
            if result["success"]:
                self.status = CommandStatus.COMPLETED
                self.result = result
            else:
                self.status = CommandStatus.FAILED
                self.error_message = result.get("message", "Неизвестная ошибка")
            
            return result
        except Exception as e:
            self.status = CommandStatus.FAILED
            self.error_message = str(e)
            return {"success": False, "message": str(e)}

class MacroCommand(Command):
    """Макрокоманда: последовательное выполнение нескольких команд."""
    
    def __init__(self, target_agent_id: str, commands: List[Command]):
        super().__init__(target_agent_id, {"commands": [c.to_dict() for c in commands]})
        self.commands = commands
        self.current_command_index = 0
    
    def execute(self, agent: 'Agent') -> dict:
        """Выполнить все команды последовательно."""
        self.status = CommandStatus.EXECUTING
        
        for i, command in enumerate(self.commands):
            self.current_command_index = i
            result = command.execute(agent)
            
            if not result["success"]:
                # При ошибке откатываем выполненные команды
                self._undo_executed_commands(agent, i)
                self.status = CommandStatus.FAILED
                return result
        
        self.status = CommandStatus.COMPLETED
        return {"success": True, "message": f"Выполнено {len(self.commands)} команд"}
    
    def _undo_executed_commands(self, agent: 'Agent', failed_index: int):
        """Откатить выполненные команды до индекса failed_index."""
        for i in range(failed_index - 1, -1, -1):
            self.commands[i].undo(agent)

# Использование в Agent
class Agent:
    def execute_command(self, command: Command) -> dict:
        """Выполнить команду."""
        if not self.validate_command(command):
            return {"success": False, "message": "Некорректная команда"}
        
        return command.execute(self)
```

---

### 3.4. Дополнительный шаблон: Factory Method (Фабричный метод)

**Название шаблона:** Factory Method (Фабричный метод)

**Место применения:**
- **Создание агентов**: создание экземпляров различных типов роботов на основе конфигурации
- **Создание команд**: создание объектов команд из словарных структур
- **Создание стратегий**: создание стратегий приоритизации на основе настроек

**Обоснование рентабельности:**

1. **Проблема, которую решает:**
   - Централизованное создание объектов: вся логика создания в одном месте
   - Расширяемость: легко добавлять новые типы роботов и команд без изменения клиентского кода

2. **Улучшения:**
   - **Инкапсуляция**: скрывает детали создания объектов
   - **Гибкость**: можно создавать объекты на основе конфигурации, данных из файла, или пользовательского ввода

3. **Выгоды для централизованной системы:**
   - Конфигурация системы может задаваться через JSON/YAML файл, из которого автоматически создаются все необходимые агенты
   - Команды, приходящие через внешний API в виде словарей, автоматически преобразуются в соответствующие объекты Command
   - При добавлении нового типа робота достаточно добавить его в фабрику, не изменяя код регистрации

**Пример реализации:**

```python
from typing import Dict, Type

class AgentFactory:
    """Фабрика для создания агентов."""
    
    _agent_classes: Dict[str, Type[Agent]] = {
        "bulldozer": Bulldozer,
        "loader": Loader,
        "truck": Truck
    }
    
    @classmethod
    def register_agent_type(cls, agent_type: str, agent_class: Type[Agent]):
        """Зарегистрировать новый тип агента."""
        cls._agent_classes[agent_type] = agent_class
    
    @classmethod
    def create_agent(cls, agent_type: str, agent_id: str, initial_position: Position, **kwargs) -> Agent:
        """
        Создать агента заданного типа.
        
        Args:
            agent_type: Тип агента ("bulldozer", "loader", "truck")
            agent_id: Уникальный идентификатор агента
            initial_position: Начальная позиция
            **kwargs: Дополнительные параметры для конкретного типа агента
            
        Returns:
            Agent: Созданный агент
        """
        if agent_type not in cls._agent_classes:
            raise ValueError(f"Неизвестный тип агента: {agent_type}")
        
        agent_class = cls._agent_classes[agent_type]
        return agent_class(agent_id, initial_position, **kwargs)
    
    @classmethod
    def create_from_config(cls, config: dict) -> Agent:
        """Создать агента из конфигурационного словаря."""
        return cls.create_agent(
            config["type"],
            config["id"],
            Position.from_dict(config["initial_position"]),
            **config.get("parameters", {})
        )

class CommandFactory:
    """Фабрика для создания команд из словарных структур."""
    
    _command_classes: Dict[str, Type[Command]] = {
        "scrape_material": ScrapeMaterialCommand,
        "load_material": LoadMaterialCommand,
        "transport_material": TransportMaterialCommand,
    }
    
    @classmethod
    def create_from_dict(cls, command_dict: dict) -> Command:
        """Создать команду из словаря."""
        command_type = command_dict.get("command_type")
        
        if command_type not in cls._command_classes:
            raise ValueError(f"Неизвестный тип команды: {command_type}")
        
        command_class = cls._command_classes[command_type]
        return command_class(
            command_dict["target_agent_id"],
            command_dict.get("parameters", {})
        )
```

---

## Заключение

Предложенная архитектура обеспечивает:

1. **Масштабируемость**: легко добавлять новые типы роботов и расширять функциональность
2. **Централизованное управление**: единая точка контроля всех агентов через CentralController
3. **Гибкость**: использование шаблонов проектирования позволяет адаптировать систему к различным сценариям
4. **Поддерживаемость**: четкое разделение ответственности между модулями
5. **Готовность к симуляции**: структура модулей позволяет легко интегрировать физический движок и симулятор

Архитектура готова к дальнейшей разработке симулятора и может быть расширена дополнительными компонентами (система логирования, анализ производительности, система резервного копирования и т.д.).

