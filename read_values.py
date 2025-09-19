# read_values.py

import handle_command
import threading
import time
import sys
import serial_interface  # Damit wir SerialInterface nutzen können
from handle_files import save_readings_to_file, save_matched_entries_to_file, save_last_lines_to_file   
from keithley_interface import KeithleyInterface  # Keithley-Interface importieren
import data_parsing
import conditions  # Für eventuelle weitere Checks (optional)
from ohm2temp import ohm2temp  # Umrechnung von Ohm in °C
import math

# Globale Variablen
readings = []           # Liste aller Basisdaten (TCP, Klimet)
matched_entries = []    # Liste der 5-Sekunden-Datensätze (gesammelte Keithley‑Messungen inkl. Mittelwert)
running = False         # Steuerflag für den Leseprozess
read_thread = None
last_set_temp = "NA"    # Sollwert Temperatur
last_set_humi = "NA"    # Sollwert Feuchte
serial_intf = None      # Serielle Schnittstelle
keithley_inst = None    # Instanz des Keithley-Interfaces

# Zustandsvariablen für den Aufnahmezyklus
current_state = "waiting"   # "waiting" oder "recording"
last_klimet_data = None      # Letzter Klimet-Datensatz
keithley_buffer = []         # Buffer für Keithley-Messungen im Recording‑Modus
last_log_time = time.time()  # Zeitpunkt der letzten 5‑Sekunden‑Messung
last_moving_avg = None       # Tuple: (avg_ohm, avg_temp, avg_volt)

# Toleranzwerte (anpassen falls gewünscht)
TEM_TOL = 0.1      # ±t °C für TCP
HUM_TOL = 1      # ±rf % für TCP
MEAN_TEMP_TOL = 2     # ±t °C für gleitenden Mittelwert (aus Keithley, umgerechnet)
MEAN_HUMI_TOL = 10     # ±rf % (nach Multiplikation) für gleitenden Mittelwert der Voltwerte

def reading_process():
    global running, readings, serial_intf, keithley_inst, matched_entries
    global last_set_temp, last_set_humi, current_state, last_klimet_data
    global keithley_buffer, last_log_time, last_moving_avg
    new_device_str = None
    function_id = '11004'
    temp_id = '1'
    humi_id = '2'
    try:
        target_temp = float(last_set_temp)
        target_humi = float(last_set_humi)
    except ValueError:
        print("Ungültige Sollwerte.")
        return
    
    # -- Änderung: Abfrage, ob wir die Feuchte-Prüfung komplett überspringen wollen
    #    Gilt nur, wenn Temperatur < 10°C UND Feuchte = 0% wirklich gewünscht sind.
    skip_humidity_check = (target_temp < 10 and target_humi == 0)

    keithley_inst = KeithleyInterface() # Keithley-Interface erzeugen
    while running:
        try:
            response_temp = handle_command.send_command(function_id, temp_id)   # --- Abfrage der TCP-Daten vom Klimaschrank ---
            temperature = data_parsing.parse_value(response_temp)
            response_humi = handle_command.send_command(function_id, humi_id)
            humidity = data_parsing.parse_value(response_humi)
            # 2) KlimetA30I per Serial abfragen:
            if serial_intf is not None: # --- Abfrage der Klimet-Daten (Serial) ---
                serial_intf.send_command("AQ")
                time.sleep(0.1)
                response_line = serial_intf.read_line()
                # print(f"[DEBUG] Empfangen: '{response_line}' (Länge: {len(response_line)})")
            else:
                response_line = "NoSerial"

            if response_line and response_line.strip():
                klimet_fields = data_parsing.parse_klimet_data(response_line, indices_to_use=[4,5,6,7,9])
                if klimet_fields is not None:
                    new_device_str = ",".join(klimet_fields)
                else:
                    new_device_str = None
                    print("klimet_fields' ist leer")
            else:
                klimet_fields = []
                new_device_str = None
                print("response_line and response_line.strip()' fehlerhaft!")
            
            current_time = time.strftime("%Y-%m-%d %H:%M:%S")
            combined_entry = [last_set_temp, last_set_humi, current_time, temperature, humidity] + klimet_fields
            readings.append(combined_entry) # Speichere Basisdaten in readings
            # --- Zustandsmaschine ---
            if current_state == "waiting":  # Im waiting‑Modus: Warte auf einen neuen Klimet‑Wert
                # print(f"Wartet auf neuen Klimetwert...")   # Kontrollausgabe
                if new_device_str is not None and (last_klimet_data is None or new_device_str != last_klimet_data):
                # if last_klimet_data and new_device_str != last_klimet_data:
                    print(f"Neuer Klimetwert vorhanden.")   # Kontrollausgabe
                    try:
                        curr_temp = float(temperature)
                        curr_humi = float(humidity)
                    except Exception as e:
                        print(f"Fehler beim Parsen TCP-Daten: {e}")
                        curr_temp = curr_humi = 0
                    absTemDif = abs(curr_temp - target_temp)
                    absHumDif = abs(curr_humi - target_humi)

                    # -- Änderung: Nur wenn wir Feuchte explizit ignorieren wollen,
                    #    prüfen wir NUR die Temperatur. Ansonsten Temp + Feuchte.
                    if skip_humidity_check:
                        # Nur Temperatur prüfen
                        if absTemDif <= TEM_TOL:
                            print(f"Kammerwerte in Toleranz (nur Temp).")
                            current_state = "recording"
                            keithley_buffer.clear()
                            last_log_time = time.time()
                            print(f"Wechsle in 'recording'-Modus.")
                        else:
                            print("Neuer Klimet-Wert, aber Temperatur nicht in Toleranz.")
                    else:
                        # Temperatur und Feuchte prüfen
                        if absTemDif <= TEM_TOL and absHumDif <= HUM_TOL:
                            print(f"Kammerwerte in Toleranz (Temp und Feuchte).")
                            current_state = "recording"
                            keithley_buffer.clear()
                            last_log_time = time.time()
                            print(f"Wechsle in 'recording'-Modus.")
                        else:
                            print("Neuer Klimet-Wert, aber Temp/Feuchte nicht in Toleranz.")

                    last_klimet_data = new_device_str
            elif current_state == "recording":  # Erhebe Keithley-Messungen alle 5 Sekunden
                if time.time() - last_log_time >= 5:
                    if keithley_inst is not None:
                        raw_values = keithley_inst.measure_once()                   # Erwartet 12 Werte (Strings)
                        ohm_values = [float(x) for x in raw_values[:6]]             # 6 Werte (Strings)
                        temp_values = [ohm2temp(float(x)) for x in raw_values[:6]]  # 6 Werte (Strings)
                        volt_values = [float(x) * 100 for x in raw_values[6:]]      # 6 Werte (Strings)
                        truncated_volt = [math.trunc(v * 100) / 100 for v in volt_values]
                        keithley_buffer.append({
                            "ohm": ohm_values,
                            "temp": temp_values,
                            "volt": truncated_volt
                        })
                        last_log_time = time.time()
                        # print(f"Keithley-Messung durchgeführt (alle 5 Sekunden).")
                    else:
                        print(f"Fehler beim Keithley Init")
                        ohm_values = [0]*6
                        temp_values = [0]*6
                        truncated_volt = [0]*6

                    # Fenstergröße festlegen
                    window_size = 10
                    
                    # Falls Buffer kleiner als 10 Einträge ist, nimm alle.
                    if len(keithley_buffer) >= window_size:
                        windowed_buffer = keithley_buffer[-window_size:]  # Nur letzte 10 Einträge
                    else:
                        windowed_buffer = keithley_buffer
                        
                    # n = len(keithley_buffer)    # Berechne den gleitenden Mittelwert aus dem Buffer
                    n = len(windowed_buffer)
                    if n > 0:
                        sum_ohm = [0]*6
                        sum_temp = [0]*6
                        sum_volt = [0]*6
                        # for meas in keithley_buffer:
                        for meas in windowed_buffer:
                            for i in range(6):
                                sum_ohm[i] += meas["ohm"][i]
                                sum_temp[i] += meas["temp"][i]
                                sum_volt[i] += meas["volt"][i]
                        avg_ohm = [s/n for s in sum_ohm]
                        avg_temp = [s/n for s in sum_temp]
                        truncated_avg_temp = [math.trunc(avg_t * 1000) / 1000 for avg_t in avg_temp]
                        avg_volt = [s/n for s in sum_volt]
                        truncated_avg_volt = [math.trunc(avg_v * 100) / 100 for avg_v in avg_volt]
                        last_moving_avg = (avg_ohm, truncated_avg_temp, truncated_avg_volt)
                    else:
                        avg_ohm = [0]*6
                        avg_temp = [0]*6
                        avg_volt = [0]*6
                        last_moving_avg = (avg_ohm, avg_temp, avg_volt)

                    row = [target_temp, target_humi, current_time, temperature, humidity] + \
                          (klimet_fields if klimet_fields else []) + \
                          ohm_values + truncated_volt + temp_values + truncated_avg_temp + truncated_avg_volt

                    matched_entries.append(row) # Speichere den aktuellen 5-Sekunden-Datensatz in matched_entries
                    print(f"5-Sekunden-Datensatz in matched_entries gespeichert.")

                # Falls ein neuer Klimet-Wert erkannt wird während recording:
                if new_device_str is not None and (last_klimet_data is None or new_device_str != last_klimet_data):
                    # Hier prüfen wir erst, ob genügend Messungen vorliegen:
                                        # Beispiel: Wir gehen davon aus, dass klimet_fields 5 Werte hat
                    new_klimet_fields = klimet_fields  # Das sind die aktuell empfangenen Klimet-Daten

                    # Letzte Zeile in matched_entries nur dann ändern, wenn vorhanden
                    if matched_entries:
                        klimet_start_index = 5  # Ab hier stehen Klimet-Daten
                        klimet_end_index   = klimet_start_index + len(new_klimet_fields)

                        # Klimet-Werte in der *allerletzten* Zeile überschreiben
                        matched_entries[-1][klimet_start_index:klimet_end_index] = new_klimet_fields

                        print("Klimet-Werte in letzter Zeile aktualisiert.")

                    # Wichtig: Aktualisieren, damit wir nicht nochmal updaten
                    # last_klimet_data = new_device_str
                    min_samples = 3
                    if len(keithley_buffer) < min_samples:
                        print(f"Neue Klimet-Daten erhalten, aber nur {len(keithley_buffer)} Messungen – Aufnahmezyklus fortsetzen.")
                        last_klimet_data = new_device_str
                    else:
                        n = len(keithley_buffer)
                        sum_temp = [0]*6
                        sum_volt = [0]*6
                        for meas in keithley_buffer:
                            for i in range(6):
                                sum_temp[i] += meas["temp"][i]
                                sum_volt[i] += meas["volt"][i]
                        avg_temp = [s/n for s in sum_temp]
                        avg_volt = [s/n for s in sum_volt]
                        temp_ok = all(abs(val - target_temp) <= MEAN_TEMP_TOL for val in avg_temp)
                        humi_ok = all(abs(val - target_humi) <= MEAN_HUMI_TOL for val in avg_volt)
                        # -- Änderung: Im "recording" prüfen wir je nach skip_humidity_check
                        if skip_humidity_check:
                            # Nur Temp-Vergleich entscheidet
                            if temp_ok:
                                current_state = "finish"
                            else:
                                print(f"Temperatur nicht in Toleranz – starte neuen Aufnahmezyklus.")
                                keithley_buffer.clear()
                                last_log_time = time.time()
                        else:
                            # Temp und Feuchte
                            if temp_ok and humi_ok:
                                current_state = "finish"
                            else:
                                print(f"Gleitende Mittelwerte nicht in Toleranz – starte neuen Aufnahmezyklus.")
                                keithley_buffer.clear()
                                last_log_time = time.time()
                        last_klimet_data = new_device_str

            elif current_state == "finish":
                print("5-Skunden-Intervall Messungen wurden durchgeführt")
            print(f"\033[22;0HChamber: T={temperature}, H={humidity}", end="", flush=True)   # Kontrollausgabe
            print(f"\033[23;0HAktueller Case = {current_state}", end="", flush=True)   # Kontrollausgabe
            time.sleep(1)
        except Exception as e:
            print(f"Error in reading_process: {e}")
            break
    if keithley_inst is not None:
        keithley_inst.close()
        keithley_inst = None

def start_reading():
    """Startet den Leseprozess in einem separaten Thread."""
    global running, read_thread, serial_intf, current_state
    if running:
        print("Leseprozess läuft bereits.")
        return
    import serial_interface  # Sicherstellen, dass serial_interface verfügbar ist
    port = "COM6"
    try:
        serial_intf = serial_interface.SerialInterface(port)
        print(f"Serielle Schnittstelle '{port}' geöffnet.")
    except Exception as e:
        print(f"Konnte serielle Schnittstelle nicht öffnen: {e}")
        serial_intf = None
    running = True
    current_state = "waiting"  # Zustand initialisieren
    read_thread = threading.Thread(target=reading_process, daemon=True)
    read_thread.start()

def stop_reading():
    """Stoppt den Leseprozess und speichert die Daten in Dateien."""
    global running, read_thread, serial_intf
    if running:
        running = False
        read_thread.join()
        print("\nLeseprozess gestoppt.")
        if serial_intf:
            serial_intf.close()
            serial_intf = None
            print("Serielle Schnittstelle geschlossen.")
        date_str = time.strftime("%d_%m_%Y_%H%M%S")
        filename = f"t_{last_set_temp}_rf_{last_set_humi}_{date_str}.txt"
        save_readings_to_file(filename, readings)
        matched_filename = f"t_{last_set_temp}_rf_{last_set_humi}_{date_str}_matched.txt"
        save_matched_entries_to_file(matched_filename, matched_entries)
        last_line_filename = f"t_{last_set_temp}_rf_{last_set_humi}_{date_str}_last_line.txt"
        save_last_lines_to_file(last_line_filename, readings, matched_entries)
    else:
        print("Leseprozess läuft nicht.")

if __name__ == "__main__":
    running = True
    start_reading()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        stop_reading()