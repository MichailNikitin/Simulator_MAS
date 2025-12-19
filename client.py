import pygame
import socket
import json
import sys

# --- Конфигурация ---
SERVER_IP = 'localhost'  # Замените на IP сервера, если нужно
PORT = 5555

WIDTH, HEIGHT = 800, 600
BG_COLOR = (30, 30, 35)
GRID_COLOR = (50, 50, 60)

ROBOT_TYPES = {
    "Bulldozer": {"color": (255, 200, 0), "desc": "Бульдозер"},
    "DumpTruck": {"color": (200, 50, 50), "desc": "Самосвал"},
    "Excavator": {"color": (50, 150, 200), "desc": "Экскаватор"}
}


class GameClient:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Swarm Robotics Simulator")
        self.clock = pygame.time.Clock()
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket_file = None  # Для чтения строк
        self.my_robot_type = None

    def draw_grid(self):
        block_size = 40
        for x in range(0, WIDTH, block_size):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, block_size):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (WIDTH, y))

    def draw_robot(self, p_data):
        x, y = int(p_data['x']), int(p_data['y'])
        color = p_data['color']
        r_type = p_data['type']

        if r_type == "Bulldozer":
            pygame.draw.rect(self.screen, color, (x - 15, y - 15, 30, 30))
            pygame.draw.rect(self.screen, (200, 200, 200), (x - 15, y - 20, 30, 5))
        elif r_type == "DumpTruck":
            pygame.draw.rect(self.screen, color, (x - 10, y - 20, 20, 40))
        elif r_type == "Excavator":
            pygame.draw.circle(self.screen, color, (x, y), 15)
            pygame.draw.line(self.screen, (200, 200, 200), (x, y), (x + 20, y - 20), 4)

    def menu_screen(self):
        font = pygame.font.SysFont('Arial', 30)
        running = True
        selected = None

        while running:
            self.screen.fill(BG_COLOR)
            title = font.render("Выберите робота (1, 2 или 3):", True, (255, 255, 255))
            self.screen.blit(title, (WIDTH // 2 - 200, 100))

            y_off = 200
            options = [("1. Бульдозер", "Bulldozer"), ("2. Самосвал", "DumpTruck"), ("3. Экскаватор", "Excavator")]

            for text, key in options:
                col = ROBOT_TYPES[key]["color"]
                label = font.render(text, True, col)
                self.screen.blit(label, (WIDTH // 2 - 100, y_off))
                y_off += 60

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit();
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1: selected = "Bulldozer"
                    if event.key == pygame.K_2: selected = "DumpTruck"
                    if event.key == pygame.K_3: selected = "Excavator"

            if selected:
                self.my_robot_type = selected
                running = False

    def connect(self):
        try:
            self.client_socket.connect((SERVER_IP, PORT))
            # Создаем обертку для чтения
            self.socket_file = self.client_socket.makefile('r')

            init_packet = {
                "type": self.my_robot_type,
                "color": ROBOT_TYPES[self.my_robot_type]["color"]
            }
            # ВАЖНО: Добавляем \n в конце
            self.client_socket.sendall((json.dumps(init_packet) + "\n").encode('utf-8'))
        except Exception as e:
            print(f"Ошибка подключения: {e}")
            sys.exit()

    def run(self):
        self.menu_screen()
        self.connect()

        running = True
        while running:
            keys = pygame.key.get_pressed()
            input_data = {
                "keys": {
                    "up": keys[pygame.K_UP] or keys[pygame.K_w],
                    "down": keys[pygame.K_DOWN] or keys[pygame.K_s],
                    "left": keys[pygame.K_LEFT] or keys[pygame.K_a],
                    "right": keys[pygame.K_RIGHT] or keys[pygame.K_d]
                }
            }

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            try:
                # Отправляем ввод с новой строкой
                self.client_socket.sendall((json.dumps(input_data) + "\n").encode('utf-8'))

                # Читаем ответ (строку)
                response_line = self.socket_file.readline()
                if not response_line:
                    print("Сервер закрыл соединение")
                    running = False
                    continue

                players_state = json.loads(response_line)

                # Отрисовка
                self.screen.fill(BG_COLOR)
                self.draw_grid()
                for p_id, p_data in players_state.items():
                    self.draw_robot(p_data)

                pygame.display.flip()
                self.clock.tick(60)

            except (socket.error, json.JSONDecodeError) as e:
                print(f"Ошибка сети: {e}")
                running = False

        pygame.quit()


if __name__ == "__main__":
    GameClient().run()