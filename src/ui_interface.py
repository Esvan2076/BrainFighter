import pyqtgraph as pg
from PyQt6 import QtCore

class MainWindow:
    def __init__(self):
        self.win = pg.GraphicsLayoutWidget(title="Brain Fighter - SISTEMA DE CONTROL PRO")
        self.win.resize(1100, 600)
        
        self.p = self.win.addPlot(row=0, col=0, title="Energía Cerebral en Tiempo Real")
        self.p.setYRange(0, 8000)
        self.curve = self.p.plot(pen=pg.mkPen((0, 255, 150), width=2))
        
        self.line_min = self.p.addLine(y=1000, pen=pg.mkPen('w', style=QtCore.Qt.PenStyle.DashLine), label="Umbral Reposo")
        self.line_max = self.p.addLine(y=4000, pen=pg.mkPen('m', style=QtCore.Qt.PenStyle.DashLine), label="Umbral Acción Alta")

        self.state_label = self.win.addLabel(
            "PULSA 'C' PARA EMPEZAR CALIBRACIÓN", 
            row=1, col=0, color='#FFFF00', size='22pt', bold=True
        )

        self.key_press_callback = None
        self.win.keyPressEvent = self.handle_keys

    def handle_keys(self, event):
        if self.key_press_callback:
            self.key_press_callback(event)
            
    def update_graph(self, energy):
        self.curve.setData([energy] * 50)
        
    def update_threshold_lines(self, min_val, max_val):
        self.line_min.setValue(min_val)
        self.line_max.setValue(max_val)
        
    def set_status(self, text, color):
        self.state_label.setText(text, color=color)

    def show(self):
        self.win.show()