#modulo con la funcion para insertar los datos
import mysql.connector

def insertar(temperatura, humedad, luminosidad):
    databases = mysql.connector.connect(host = "localhost", 
                                   user = "root", 
                                   password = "root11",
                                    database = "invernadero_db")

    cursor = databases.cursor()

    sql = "INSERT INTO conexion_mqtt (EstadoActualPuerta, ContadorIngresos) VALUES(%s, %s)"

    valores = (temperatura, humedad, luminosidad)

    cursor.execute(sql, valores)

    databases.commit()
    print(f"\ndatos guardados", temperatura, humedad, luminosidad)
    databases.close()