import numpy as np
from collections import deque
from brainflow.board_shim import BoardShim
from brainflow.data_filter import DataFilter, FilterTypes, DetrendOperations, NoiseTypes

class BCIEngine:
    def __init__(self, board_id):
        self.sampling_rate = BoardShim.get_sampling_rate(board_id)
        self.motor_channels = BoardShim.get_eeg_channels(board_id)[2:6]
        self.energy_buffer = deque(maxlen=7)

    def filtrar(self, data):
        s = np.ascontiguousarray(data.copy())
        DataFilter.detrend(s, DetrendOperations.CONSTANT.value)
        DataFilter.remove_environmental_noise(s, self.sampling_rate, NoiseTypes.SIXTY.value)
        DataFilter.perform_bandpass(s, self.sampling_rate, 5.0, 50.0, 2, FilterTypes.BUTTERWORTH.value, 0)
        return s

    def get_avg_energy(self, raw_data):
        max_pico = 0
        for ch in self.motor_channels:
            sig = self.filtrar(raw_data[ch])
            pico = np.max(np.abs(sig[-15:]))
            if pico > max_pico: max_pico = pico
        
        self.energy_buffer.append(max_pico)
        return sum(self.energy_buffer) / len(self.energy_buffer)

    def calibrate_thresholds(self, calib_data):
        # Umbrales altos y estrictos para zonas de reposo y acción
        val_rest = np.percentile(calib_data[0], 85)
        val_mid = np.percentile(calib_data[1], 85)
        val_high = np.percentile(calib_data[2], 98)

        min_deteccion = (val_rest + val_mid) / 2
        corte_acciones = (val_mid + val_high) / 2
        return min_deteccion, corte_acciones