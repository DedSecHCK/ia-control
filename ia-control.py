import sys
import os
import subprocess
import speech_recognition as sr
import pyttsx3
import logging
import shutil
import time
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QMessageBox
from PyQt5.QtCore import QThread, pyqtSignal

logging.basicConfig(filename='asistente.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

engine = pyttsx3.init()

def hablar(texto):
    engine.say(texto)
    engine.runAndWait()

class VozThread(QThread):
    comando_recibido = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.detener = False

    def run(self):
        r = sr.Recognizer()
        mic = sr.Microphone()
        while not self.detener:
            with mic as source:
                r.adjust_for_ambient_noise(source)
                logging.info("Escuchando...")
                audio = r.listen(source)
            try:
                comando = r.recognize_google(audio, language="es-ES").lower()
                logging.info(f"Comando detectado: {comando}")
                self.comando_recibido.emit(comando)
            except sr.UnknownValueError:
                logging.warning("No entendí el comando")
            except sr.RequestError:
                logging.error("Error en el servicio de reconocimiento")
            time.sleep(0.1)

def ejecutar_comando(comando, label_estado, ventana):
    comandos = {
        "abrir vscode": lambda: abrir_app("code", "VS Code"),
        "cerrar vscode": lambda: cerrar_app("Code.exe", "VS Code"),
        "abrir notepad": lambda: abrir_app("notepad.exe", "Notepad"),
        "cerrar notepad": lambda: cerrar_app("notepad.exe", "Notepad"),
        "suspender computadora": lambda: suspender_pc(ventana),
        "apagar computadora": lambda: apagar_pc(ventana),
    }

    for clave, accion in comandos.items():
        if clave in comando:
            try:
                resultado = accion()
                if resultado:
                    label_estado.setText(resultado)
                    logging.info(resultado)
                return
            except Exception as e:
                error_msg = f"Error al ejecutar '{clave}': {e}"
                hablar("Hubo un error")
                label_estado.setText(error_msg)
                logging.error(error_msg)
                return

    hablar("No reconocí el comando")
    label_estado.setText("Estado: Comando no reconocido")
    logging.warning(f"Comando no reconocido: {comando}")

def abrir_app(app, nombre):
    try:
        path = shutil.which(app) or app
        subprocess.Popen([path])
        hablar(f"Abriendo {nombre}")
        return f"Estado: {nombre} abierto"
    except FileNotFoundError:
        hablar(f"No se pudo abrir {nombre}")
        return f"Estado: Error al abrir {nombre}"

def cerrar_app(proceso, nombre):
    try:
        os.system(f"taskkill /im {proceso} /f")
        hablar(f"Cerrando {nombre}")
        return f"Estado: {nombre} cerrado"
    except Exception as e:
        logging.error(f"Error al cerrar {nombre}: {e}")
        return f"Estado: Error al cerrar {nombre}"

def suspender_pc(ventana):
    if confirmar_accion(ventana, "Suspender la computadora"):
        try:
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            hablar("Suspenderé la computadora")
            return "Estado: Suspensión activada"
        except Exception as e:
            logging.error(f"Error al suspender: {e}")
            return "Estado: Error al suspender"
    else:
        hablar("Acción cancelada")
        return "Estado: Suspensión cancelada"

def apagar_pc(ventana):
    if confirmar_accion(ventana, "Apagar la computadora"):
        try:
            os.system("shutdown /s /t 0")
            hablar("Apagando la computadora")
            return "Estado: Apagando"
        except Exception as e:
            logging.error(f"Error al apagar: {e}")
            return "Estado: Error al apagar"
    else:
        hablar("Acción cancelada")
        return "Estado: Apagado cancelado"

def confirmar_accion(ventana, mensaje):
    reply = QMessageBox.question(ventana, 'Confirmación', f"¿Estás seguro de {mensaje.lower()}?",
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
    return reply == QMessageBox.Yes

class AsistenteGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Asistente de Escritorio por Voz")
        self.setGeometry(300, 300, 400, 200)

        layout = QVBoxLayout()

        self.label_bienvenida = QLabel("Bienvenido al sistema", self)
        layout.addWidget(self.label_bienvenida)

        self.label_estado = QLabel("Estado: Esperando comando...", self)
        layout.addWidget(self.label_estado)

        self.boton_detener = QPushButton("Detener Voz", self)
        self.boton_detener.clicked.connect(self.detener_voz)
        layout.addWidget(self.boton_detener)

        self.boton_salir = QPushButton("Salir", self)
        self.boton_salir.clicked.connect(self.close)
        layout.addWidget(self.boton_salir)

        self.setLayout(layout)

        self.hilo_voz = VozThread()
        self.hilo_voz.comando_recibido.connect(lambda c: ejecutar_comando(c, self.label_estado, self))
        self.hilo_voz.start()

        hablar("Bienvenido al sistema, listo para recibir comandos")

    def detener_voz(self):
        self.hilo_voz.detener = True
        self.label_estado.setText("Estado: Voz detenida")
        logging.info("Hilo de voz detenido")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = AsistenteGUI()
    ventana.show()
    sys.exit(app.exec_())
