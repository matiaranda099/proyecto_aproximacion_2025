from insert_datos import insertar

#modulo que recibe los mensajes y los sube a la base de datos

from insert_datos import insertar

temperatura = None
humedad = None

def seniales(cliente, datosUsuario, msg):
    global invernadero

    if msg.topico == "invernadero" and msg.topico == "humedad":
        temperatura = msg.payload.decode()
        humedad = msg.payload.decode()
        print(f"\n temperatura a {temperatura}°C, humedad a {humedad}%")

    

    # cuando ambos valores están listos, insertamos y reseteamos
    if humedad is not None and temperatura is not None:
        insertar(humedad, temperatura)
        humedad = None
        temperatura = None
