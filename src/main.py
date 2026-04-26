import sys
import signal
from PyQt6 import QtCore, QtWidgets
from brainflow.board_shim import BoardShim, BrainFlowInputParams, BoardIds

from bci_engine import BCIEngine
from ui_interface import MainWindow
from udp_client import UDPClient

class FinalFighterApp:
    def __init__(self, board):
        self.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
        self.board = board
        
        self.bci = BCIEngine(BoardIds.UNICORN_BOARD.value)
        self.udp = UDPClient(ip="127.0.0.1", port=4242)
        self.ui = MainWindow()
        self.ui.key_press_callback = self.handle_keys

        # Variables de lógica
        self.min_deteccion = 1000.0
        self.corte_acciones = 4000.0
        self.bloqueo_accion = False
        self.confirm_counter = 0
        self.CONFIRM_THRESHOLD = 10
        
        # Calibración
        self.is_calibrating = False
        self.calib_stage = 0 
        self.calib_data = {0: [], 1: [], 2: []}
        self.calib_timer = QtCore.QElapsedTimer()
        self.calib_duration = 5000 

        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_loop)
        self.timer.start(16)

    def handle_keys(self, event):
        if event.text().lower() == 'c' and not self.is_calibrating:
            self.is_calibrating = True
            self.calib_stage = 0
            self.calib_data = {0: [], 1: [], 2: []}
            self.calib_timer.start()
            print(">>> Calibración iniciada...")

    def update_loop(self):
        if self.board.get_board_data_count() < 150: return
        raw_data = self.board.get_current_board_data(250)
        
        avg_energy = self.bci.get_avg_energy(raw_data)
        self.ui.update_graph(avg_energy)

        if self.is_calibrating:
            self.run_calibration(avg_energy)
        else:
            self.run_game_logic(avg_energy)

    def run_calibration(self, energy):
        elapsed = self.calib_timer.elapsed()
        stages = ["QUÉDATE QUIETO (REPOSO)", "MUEVE LOS PIES (SALTO)", "MUEVE LAS MANOS (DISPARO)"]
        
        if self.calib_stage < 3:
            self.calib_data[self.calib_stage].append(energy)
            countdown = int((self.calib_duration - elapsed) / 1000) + 1
            self.ui.set_status(f"CALIBRANDO: {stages[self.calib_stage]} | {countdown}s", "#00FFFF")

            if elapsed >= self.calib_duration:
                self.calib_stage += 1
                self.calib_timer.restart()
                if self.calib_stage == 3:
                    self.is_calibrating = False
                    self.min_deteccion, self.corte_acciones = self.bci.calibrate_thresholds(self.calib_data)
                    self.ui.update_threshold_lines(self.min_deteccion, self.corte_acciones)
                    self.ui.set_status("CALIBRACIÓN FINALIZADA - LISTO PARA JUGAR", "#00FF00")
                    print(f"Umbrales -> Min: {self.min_deteccion:.0f}, Max: {self.corte_acciones:.0f}")

    def run_game_logic(self, avg_energy):
        # 1. ZONA ALTA (MANOS / DISPARO)
        if avg_energy >= self.corte_acciones:
            self.bloqueo_accion = True 
            self.confirm_counter = 0
            self.procesar_estado("MANOS", "¡MANOS! 👊 (DISPARANDO)", "#00FF00", avg_energy)

        # 2. ZONA MEDIA (PIES / SALTO)
        elif self.min_deteccion <= avg_energy < self.corte_acciones:
            if not self.bloqueo_accion:
                self.confirm_counter += 1
                if self.confirm_counter >= self.CONFIRM_THRESHOLD:
                    self.procesar_estado("PIES", "¡PIES! 🦶 (SALTANDO)", "#FF00FF", avg_energy)
                else:
                    self.ui.set_status(f"FILTRANDO... | Energía: {avg_energy:.0f}", "#FFFF00")
            else:
                self.ui.set_status(f"DESCENSO PROTEGIDO | Energía: {avg_energy:.0f}", "#FFA500")

        # 3. ZONA DE REPOSO
        else:
            self.bloqueo_accion = False 
            self.confirm_counter = 0
            self.procesar_estado("NADA", "REPOSO (Zzz)", "#AAAAAA", avg_energy)

    def procesar_estado(self, comando, texto, color, energia):
        self.ui.set_status(f"ESTADO: {texto} | E: {energia:.0f}", color)
        self.udp.send(comando)

    def run(self):
        self.ui.show()
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        self.app.exec()

def main():
    params = BrainFlowInputParams()
    params.serial_port = 'COM5'
    board = BoardShim(BoardIds.UNICORN_BOARD.value, params)
    try:
        print(">>> Iniciando Unicorn Board...")
        board.prepare_session()
        board.start_stream()
        app = FinalFighterApp(board)
        app.run()
    except Exception as e:
        print(f"Error crítico: {e}")
    finally:
        if board.is_prepared():
            board.stop_stream()
            board.release_session()
        print(">>> Sistema apagado. ¡Vámonos, Papu!")

if __name__ == "__main__":
    main()