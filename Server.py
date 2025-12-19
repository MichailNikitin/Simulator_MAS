import socket
import threading
import json

# --- Конфигурация ---
HOST = '0.0.0.0'
PORT = 5555

players = {}
lock = threading.Lock()


def handle_client(conn, addr):
    print(f"[НОВОЕ ПОДКЛЮЧЕНИЕ] {addr} присоединился.")
    player_id = f"{addr[0]}:{addr[1]}"

    # Создаем файловый обертку для удобного чтения строк
    socket_file = conn.makefile('r')

    try:
        # 1. Читаем первую строку (инициализация)
        line = socket_file.readline()
        if not line:
            return

        setup_info = json.loads(line)

        with lock:
            players[player_id] = {
                "id": player_id,
                "x": 400,
                "y": 300,
                "type": setup_info.get("type", "Bulldozer"),
                "color": setup_info.get("color", (255, 255, 0)),
            }

        # 2. Основной цикл
        while True:
            # Читаем команду (ждем строку с \n)
            line = socket_file.readline()
            if not line:
                break

            command = json.loads(line)

            with lock:
                if player_id in players:
                    p = players[player_id]
                    speed = 5
                    if command["keys"]["up"]: p["y"] -= speed
                    if command["keys"]["down"]: p["y"] += speed
                    if command["keys"]["left"]: p["x"] -= speed
                    if command["keys"]["right"]: p["x"] += speed

                    p["x"] = max(0, min(800, p["x"]))
                    p["y"] = max(0, min(600, p["y"]))

            # Отправляем состояние мира ОБРАТНО с символом новой строки
            with lock:
                world_state = json.dumps(players)

            # ВАЖНО: Добавляем \n в конец сообщения
            try:
                conn.sendall((world_state + "\n").encode('utf-8'))
            except OSError:
                break

    except (json.JSONDecodeError, ConnectionResetError, ValueError) as e:
        print(f"Ошибка с клиентом {addr}: {e}")
    finally:
        print(f"[ОТКЛЮЧЕНИЕ] {addr} вышел.")
        with lock:
            if player_id in players:
                del players[player_id]
        conn.close()


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[СЕРВЕР ЗАПУЩЕН] Порт {PORT}. IP: {socket.gethostbyname(socket.gethostname())}")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()


if __name__ == "__main__":
    start_server()