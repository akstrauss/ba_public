# serial_interface.py

import serial

class SerialInterface:
    def __init__(self, port: str, baudrate: int = 2400):
        self.ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1,        # timeout kann angepasst werden
            write_timeout=1,
            xonxoff=False,
            rtscts=False,
            dsrdtr=False
        )

    def send_command(self, command: str):
        cmd = command.upper() + '\r'
        self.ser.write(cmd.encode('ascii'))

    def read_line(self) -> str:
        line = self.ser.read_until(b'\r')   # Liest bis zum Carriage Return
        line = line.replace(b'\n', b'')     # Entferne mögliche LF (\n)
        return line.decode('ascii', errors='replace')   # Dekodiere ASCII

    def close(self):
        if self.ser.is_open:
            self.ser.close()