# mqtt_to_mysql.py
"""
Script que se suscribe al topic MQTT y guarda las lecturas en MySQL.
Requisitos: paho-mqtt, mysql-connector-python
pip install paho-mqtt mysql-connector-python
"""

import json
import time
import logging
from threading import Event

import mysql.connector
from mysql.connector import Error
import paho.mqtt.client as mqtt

# ---------- CONFIG ----------
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "invernadero/datos"

# MySQL config - ajustar según tu servidor local / Workbench
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"         # ej. root
MYSQL_PASSWORD = "admin"  # cambia
MYSQL_DB = "invernadero"

# ---------- logging ----------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("mqtt2mysql")

stop_event = Event()

# ---------- funciones MySQL ----------
def get_db_connection():
    """Devuelve una conexión nueva (o lanza excepción)."""
    return mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        autocommit=True
    )

def insertar_lectura(conn, temperatura, humedad, luminosidad, timestamp_unix, origen=None):
    sql = """
    INSERT INTO lecturas (temperatura, humedad, luminosidad, timestamp_unix, origen)
    VALUES (%s, %s, %s, %s, %s)
    """
    cursor = conn.cursor()
    cursor.execute(sql, (temperatura, humedad, luminosidad, timestamp_unix, origen))
    cursor.close()
    log.info("Insertado en DB: temp=%s hum=%s lux=%s ts=%s", temperatura, humedad, luminosidad, timestamp_unix)

# ---------- callbacks MQTT ----------
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        log.info("Conectado al broker MQTT")
        client.subscribe(MQTT_TOPIC)
        log.info("Suscrito al topic: %s", MQTT_TOPIC)
    else:
        log.error("Error de conexión MQTT, rc=%s", rc)

def on_message(client, userdata, msg):
    payload = msg.payload.decode('utf-8', errors='ignore')
    log.info("Mensaje recibido en %s: %s", msg.topic, payload)
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        log.error("Payload no es JSON válido")
        return

    # Aplicar validaciones básicas y valores por defecto
    temperatura = data.get("temperatura")
    humedad = data.get("humedad")
    luminosidad = data.get("luminosidad")
    timestamp_unix = data.get("timestamp") or int(time.time())

    # Convertir tipos (si vienen como strings)
    try:
        temperatura = float(temperatura) if temperatura is not None else None
    except Exception:
        temperatura = None
    try:
        humedad = float(humedad) if humedad is not None else None
    except Exception:
        humedad = None
    try:
        luminosidad = int(luminosidad) if luminosidad is not None else None
    except Exception:
        luminosidad = None

    # Insertar en DB con reintentos simples
    max_retries = 3
    for attempt in range(1, max_retries + 1):
        try:
            conn = get_db_connection()
            insertar_lectura(conn, temperatura, humedad, luminosidad, timestamp_unix, origen=msg.topic)
            conn.close()
            break
        except Error as e:
            log.error("Error al insertar en DB (intento %s/%s): %s", attempt, max_retries, e)
            time.sleep(2 * attempt)
    else:
        log.error("No se pudo insertar en la base de datos tras %s intentos", max_retries)

def on_disconnect(client, userdata, rc):
    log.warning("Desconectado del broker MQTT (rc=%s). Intentando reconectar...", rc)

# ---------- main ----------
def main():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect

    # Conexión continua con reintentos
    while not stop_event.is_set():
        try:
            log.info("Conectando a MQTT %s:%s ...", MQTT_BROKER, MQTT_PORT)
            client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
            client.loop_start()
            # Queda corriendo hasta que se pida detención
            while not stop_event.is_set():
                time.sleep(1)
            break
        except Exception as e:
            log.error("Error conexión MQTT: %s — reintentando en 5s", e)
            time.sleep(5)

    client.loop_stop()
    client.disconnect()
    log.info("Programa finalizado.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log.info("Interrumpido por usuario.")
        stop_event.set()
