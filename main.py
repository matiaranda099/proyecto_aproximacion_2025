import mysql.connector
import paho.mqtt.client as mqtt
from conn_mqtt import publicaciones
from insert_datos import insertar
from seniales import seniales



#conexion con el broker
broker_address = "broker.hivemq.com" 
broker_port = 1883
cliente = mqtt.Client(client_id="ClienteDePython")


cliente.on_connect = publicaciones
cliente.on_message = seniales 

cliente.connect(broker_address, broker_port)
cliente.loop_forever()