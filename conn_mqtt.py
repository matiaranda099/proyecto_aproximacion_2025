import paho.mqtt


def publicaciones(cliente, datosUsuario, flags, rc):
    if rc == 0:
        print('\nconectando al broker')
        cliente.publish('invernadero/datos')
        
    else:
        print('\nfallo la conexion con el broker')