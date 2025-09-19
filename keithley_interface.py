import pyvisa
import time
import datetime

class KeithleyInterface:
    def __init__(self, resource="USB0::0x05E6::0x6510::04639558::INSTR"):
        self.rm = pyvisa.ResourceManager()
        self.resource = resource
        self.keithley = None
        self.initialize()

    def initialize(self):
        """Öffnet die Verbindung und setzt die Grundkonfiguration."""
        try:
            self.keithley = self.rm.open_resource(self.resource)
            self.keithley.timeout = 10000                                   # 10 Sekunden Timeout
            # Initialisierung
            self.keithley.write("*RST")
            self.keithley.write("*CLS")
            self.keithley.write("FUNC 'FRES',(@101:106)")
            self.keithley.write("FRES:OCOM ON,(@101:106)")
            self.keithley.write("FRES:NPLC 1, (@101:106)")
            self.keithley.write("FUNC 'VOLT:DC',(@108:110,118:120)")
            self.keithley.write("VOLT:RANG 1,(@108:110,118:120)")
            self.keithley.write("VOLT:NPLC 1, (@108:110,118:120)")
            self.keithley.write("ROUT:SCAN:CRE (@101:106,108:110,118:120)")
            self.keithley.write("ROUT:SCAN:COUN 1")                         # 1 Durchlauf pro Trigger
            self.keithley.write("TRIG:COUN 1")                              # 1 Trigger => 1 Scan
            self.keithley.write("FORM:ASC:PREC 5")                          # Nachkommastellen
        except Exception as e:
            print("Fehler beim Initialisieren des Keithley:", e)
            self.keithley = None

    def measure_once(self):
        if self.keithley is None:
            return []
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")   # Zeitstempel für die Messung
        try:
            self.keithley.write('TRAC:CLE "defbuffer1"')                    # 1) Buffer leeren
            self.keithley.write("INIT")                                     # 2) Messung starten
            self.keithley.write("*TRG")
            self.keithley.write("*WAI")
            actual_str = self.keithley.query('TRAC:ACTual? "defbuffer1"')   # 3) Anzahl der erfassten Messpunkte
            actual_points = int(actual_str)
            if actual_points == 0:
                return []
            cmd = f'TRAC:DATA? 1,{actual_points},"defbuffer1"'              # 4) Messdaten abfragen
            data_list = self.keithley.query_ascii_values(cmd)
            return [str(val) for val in data_list]                          # 5) Nach Belieben in Strings umwandeln
        except Exception as e:
            print(f"Fehler bei der Messung: {e}")
            return []

    def close(self):
        """Verbindung zum Keithley schließen."""
        if self.keithley is not None:
            self.keithley.close()
            self.keithley = None