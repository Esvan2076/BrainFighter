import socket
import time

class UDPClient:
    def __init__(self, ip="127.0.0.1", port=4242, cooldown=0.8):
        self.ip = ip
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.cooldown = cooldown
        self.ultimo_estado = "NADA"
        self.last_trigger = 0

    def send(self, comando):
        ahora = time.time()
        if comando != self.ultimo_estado or (ahora - self.last_trigger > self.cooldown):
            try:
                self.sock.sendto(comando.encode(), (self.ip, self.port))
                self.ultimo_estado = comando
                if comando != "NADA":
                    self.last_trigger = ahora
            except Exception as e:
                print(f"Error UDP: {e}")