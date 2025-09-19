# pseudo_code.py
import time
import handle_command
import manual_control
import read_values
import dataset_temp_reHum  # Tabelle importieren

# MATCHES_PER_IDX = 1  # Wieviele Datensätze pro Tabellenwert wir sammeln möchten

def set_global_sollwerte(temp_soll, humi_soll):
    import read_values
    read_values.last_set_temp = str(temp_soll)
    read_values.last_set_humi = str(humi_soll)
    #print(f"[INFO] Globale Sollwerte: T={read_values.last_set_temp}°C / rF={read_values.last_set_humi}%")

def run_table_loop():   # Hauptschleife
    """ Regelung einschalten, Sollwerte setzen (dataset_temp_reHum), reading_process starten, 
    warten auf MATCHES_PER_IDX, reading_process stoppen, Regelung ausschalten, nächster Eintrag """
    table_data = dataset_temp_reHum.temp_and_reHum
    print(f"Messpunkt: {enumerate(table_data)}")
    for idx, (temp_soll, humi_soll) in enumerate(table_data):
        print(f"\n[INFO] === Index={idx}, Soll: T={temp_soll}°C, rF={humi_soll}% ===")  # Zielwerte anzeigen
        handle_command.send_command('11001', '1', str(temp_soll))   # Temp-Soll in Schrank laden
        handle_command.send_command('11001', '2', str(humi_soll))   # Feuchte-Soll in Schrank laden
        print("[INFO] Warte 0.5 Sekunden, damit der Schrank den neuen Sollwert anfahren kann...") # optinal, kann ggf. Weg
        time.sleep(0.5)   # 1 Sekunde warten
        manual_control.start_manual_mode()          # Regelung im Schrank Starten
        set_global_sollwerte(temp_soll, humi_soll)  # Werte Globalsetzen (Python-Variablen)
        read_values.matched_entries.clear()         # matched_entries leeren
        read_values.readings.clear()                # readings leeren
        read_values.start_reading()                 # Leseprozess starten
        while not read_values.current_state == "finish":
            time.sleep(1)
        read_values.stop_reading()      # Leseprozess stoppen 
        print(f"[INFO] Index={idx} abgeschlossen. Datensätze={len(read_values.matched_entries)}\n") # Nächster Eintrag

    print("[INFO] Alle Tabellenwerte abgearbeitet.")
    manual_control.stop_manual_mode()   # Schrank ausschalten

if __name__ == "__main__":
    run_table_loop()
    print("[INFO] Fertig mit Automatikprogramm.")