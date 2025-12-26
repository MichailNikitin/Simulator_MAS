
  Проект IoT Монитор температуры (ESP8266 + 2x DS18B20 + WebSocket)
  Описание Считывание данных с двух датчиков на одной шине и отправка JSON на сервер.
 

#include ESP8266WiFi.h
#include WebSocketsClient.h
#include OneWire.h
#include DallasTemperature.h

 ================= НАСТРОЙКИ ПОЛЬЗОВАТЕЛЯ =================

 Настройки Wi-Fi
const char ssid = YOUR_WIFI_SSID;          Имя вашей сети
const char password = YOUR_WIFI_PASSWORD;  Пароль от сети

 Настройки WebSocket сервера
const char ws_server = 192.168.1.100;      IP-адрес или домен сервера
const int ws_port = 8080;                     Порт сервера
const char ws_path = ws;                  Путь (URL)

 Настройки оборудования
const int oneWireBus = 2;  GPIO 2 соответствует пину D4 на D1 Mini
const unsigned long sendInterval = 5000;  Интервал отправки данных (мс) - 5 секунд

 ==========================================================

 Инициализация объектов
OneWire oneWire(oneWireBus);
DallasTemperature sensors(&oneWire);
WebSocketsClient webSocket;

 Переменные для тайминга
unsigned long lastSendTime = 0;

 Переменные для хранения температур
float tempSensor1 = 0.0;
float tempSensor2 = 0.0;

 --- Обработчик событий WebSocket ---
void webSocketEvent(WStype_t type, uint8_t  payload, size_t length) {
  switch(type) {
    case WStype_DISCONNECTED
      Serial.println([WS] Отключено от сервера!);
      break;
    case WStype_CONNECTED
      Serial.printf([WS] Подключено к %sn, payload);
       При подключении можно отправить приветственное сообщение
      webSocket.sendTXT({device ESP8266_Temp_Monitor, status connected});
      break;
    case WStype_TEXT
      Serial.printf([WS] Получен текст %sn, payload);
      break;
    case WStype_BIN
    case WStype_ERROR
    case WStype_FRAGMENT_TEXT_START
    case WStype_FRAGMENT_BIN_START
    case WStype_FRAGMENT
    case WStype_FRAGMENT_FIN
      break;
  }
}

void setup() {
   Запуск Serial порта для отладки
  Serial.begin(115200);
  delay(500);
  Serial.println();
  Serial.println(=== Запуск системы мониторинга температуры ===);

   1. Инициализация датчиков
  sensors.begin();
  Serial.print(Поиск датчиков DS18B20... );
  Serial.print(Найдено );
  Serial.println(sensors.getDeviceCount());

   2. Подключение к Wi-Fi
  WiFi.begin(ssid, password);
  Serial.print(Подключение к Wi-Fi);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(.);
  }
  Serial.println();
  Serial.print(Wi-Fi подключен. IP адрес );
  Serial.println(WiFi.localIP());

   3. Настройка WebSocket клиента
  webSocket.begin(ws_server, ws_port, ws_path);
  
   Привязка функции обработки событий
  webSocket.onEvent(webSocketEvent);
  
   Настройка переподключения (если связь разорвется)
  webSocket.setReconnectInterval(5000); 
}

void loop() {
   Поддержание работы WebSocket (получение данных, пинги)
  webSocket.loop();

   Проверка таймера для отправки данных (неблокирующая задержка)
  unsigned long currentMillis = millis();
  if (currentMillis - lastSendTime = sendInterval) {
    lastSendTime = currentMillis;

     Проверка подключения к Wi-Fi перед попыткой работы
    if(WiFi.status() == WL_CONNECTED) {
      readAndSendTemperatures();
    } else {
      Serial.println(Ошибка Нет Wi-Fi соединения!);
    }
  }
}

void readAndSendTemperatures() {
  Serial.print(Запрос температур... );
  sensors.requestTemperatures();  Команда всем датчикам на шине измерить температуру
  Serial.println(Готово.);

   Считывание по индексу (0 - первый датчик, 1 - второй датчик на шине)
   Примечание порядок зависит от уникальных ID датчиков, он всегда постоянен для одних и тех же устройств
  tempSensor1 = sensors.getTempCByIndex(0);
  tempSensor2 = sensors.getTempCByIndex(1);

   Проверка на ошибки считывания (-127 означает ошибкуотсутствие датчика)
  if (tempSensor1 == DEVICE_DISCONNECTED_C) tempSensor1 = 0.0;  Или null
  if (tempSensor2 == DEVICE_DISCONNECTED_C) tempSensor2 = 0.0;

   Формирование JSON строки вручную
   Пример {s1 24.50, s2 25.10}
  String jsonString = {;
  jsonString += sensor1  + String(tempSensor1, 2) + ,;
  jsonString += sensor2  + String(tempSensor2, 2);
  jsonString += };

  Serial.print(Отправка данных );
  Serial.println(jsonString);

   Отправка на сервер
  webSocket.sendTXT(jsonString);
}