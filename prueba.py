import tkinter as tk
from tkinter import ttk
import serial
import threading
import time

PUERTO = 'COM3'  #Cambia por tu puerto real
BAUDIOS = 9600

class AppSensor:
    def __init__(self, root):
        self.root = root
        self.root.title("Monitor de Distancia HC-SR04")
        self.root.geometry("420x350")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        self.conectado = False
        self.arduino = None

        #Título
        tk.Label(
            root, text="MEDIDOR DE PROXIMIDAD", 
            font=("Segoe UI", 14, "bold"), bg="#1e1e2e", fg="#cdd6f4"
        ).pack(pady=(20, 10))

        #Valor de distancia
        self.lbl_distancia = tk.Label(
            root, text="-- cm", 
            font=("Segoe UI", 42, "bold"), bg="#1e1e2e", fg="#a6e3a1"
        )
        self.lbl_distancia.pack(pady=5)

        #Barra de proximidad
        style = ttk.Style()
        style.theme_use('default')
        style.configure("TProgressbar", thickness=20, troughcolor="#313244", background="#a6e3a1")
        
        self.barra = ttk.Progressbar(root, orient="horizontal", length=320, mode="determinate", maximum=50)
        self.barra.pack(pady=10)

        #Estado de conexión
        self.lbl_estado = tk.Label(
            root, text="Desconectado (Puerto libre para Arduino IDE)", 
            font=("Segoe UI", 10), bg="#1e1e2e", fg="#f9e2af"
        )
        self.lbl_estado.pack(pady=10)

        #liberar o tomar el puerto COM
        self.btn_conexion = tk.Button(
            root, text="Conectar Arduino", font=("Segoe UI", 11, "bold"),
            bg="#89b4fa", fg="#11111b", width=22, cursor="hand2",
            command=self.alternar_conexion
        )
        self.btn_conexion.pack(pady=10)

        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_app)

    def alternar_conexion(self):
        if not self.conectado:
            self.conectar()
        else:
            self.desconectar()

    def conectar(self):
        try:
            self.arduino = serial.Serial(PUERTO, BAUDIOS, timeout=1)
            time.sleep(2)
            self.conectado = True
            self.btn_conexion.config(text="Desconectar (Liberar COM)", bg="#f38ba8")
            self.lbl_estado.config(text="Conectado - Midiendo", fg="#a6e3a1")
            
            self.hilo = threading.Thread(target=self.leer_serial, daemon=True)
            self.hilo.start()
        except Exception:
            self.lbl_estado.config(text=f"Error: {PUERTO} ocupado (Cierra Monitor Serie)", fg="#f38ba8")

    def desconectar(self):
        self.conectado = False
        if self.arduino and self.arduino.is_open:
            self.arduino.close()
        self.btn_conexion.config(text="Conectar Arduino", bg="#1100ff")
        self.lbl_distancia.config(text="-- cm", fg="#1100ff")
        self.barra['value'] = 0
        self.lbl_estado.config(text="Puerto liberado (Ya puedes subir código en IDE)", fg="#f9e2af")

    def leer_serial(self):
        while self.conectado:
            try:
                if self.arduino and self.arduino.in_waiting > 0:
                    linea = self.arduino.readline().decode('utf-8').strip()
                    if linea.isdigit():
                        distancia = int(linea)
                        self.root.after(0, self.actualizar_interfaz, distancia)
            except Exception:
                self.root.after(0, self.desconectar)
                break

    def actualizar_interfaz(self, distancia):
        if not self.conectado:
            return
        self.lbl_distancia.config(text=f"{distancia} cm")
        cercania = max(0, 50 - min(distancia, 50))
        self.barra['value'] = cercania

        if distancia <= 15:
            color = "#ff0000"
            texto = "ALERTA: Objeto muy cerca"
        elif distancia <= 35:
            color = "#ff6200"
            texto = "PRECAUCIÓN: Acercándose"
        else:
            color = "#15ff00"
            texto = "Rango seguro"

        self.lbl_distancia.config(fg=color)
        self.lbl_estado.config(text=texto, fg=color)

    def cerrar_app(self):
        self.desconectar()
        self.root.destroy()

if __name__ == "__main__":
    ventana = tk.Tk()
    app = AppSensor(ventana)
    ventana.mainloop()

#import serial
#import time

#arduino = serial.Serial('COM3', 9600)

#time.sleep(2)

#while True:
 #   if arduino.in_waiting > 0:
  #      dato = arduino.readline().decode('utf-8').strip()
   #     print(dato)
#######################################
#import serial
#import time

#puerto = '/dev/ttyACM0'
#arduino = serial.Serial(puerto, 9600, timeout=1)
#time.sleep(2) 

#print("Iniciando lectura de sensor...")

#try:
 #   while True:
  #      if arduino.in_waiting > 0:
   #         linea = arduino.readline().decode('utf-8').strip()
    #        try:
     #           distancia = float(linea)
      #          print(f"Distancia detectada: {distancia:.1f} cm")
#
 #               
  #              if 0 < distancia < 20:
   #                 arduino.write(b'A')  
    #            else:
     #               arduino.write(b'S')  
#
 #           except ValueError:
  #                pass  

#except KeyboardInterrupt:
 #   print("\nPrograma detenido por el usuario.")
  #  arduino.write(b'S')
   # arduino.close()
