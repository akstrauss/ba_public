# start_stop.py

import time
import threading
import serial_interface
from handle_files import save_readings_to_file, save_matched_entries_to_file
import reading_process

def start_reading(
    running_ref,
    read_thread_ref,
    serial_intf_ref,
    last_set_temp_ref,
    last_set_humi_ref,
    readings,
    matched_entries,
    last_klimet_data_ref,
    keithley_inst_ref
):
    if running_ref[0]:
        print("Leseprozess läuft bereits.")
        return

    # 1) Serielle Schnittstelle
    port = "COM6"
    try:
        serial_intf_ref[0] = serial_interface.SerialInterface(port)
    except Exception as e:
        print(f"Konnte serielle Schnittstelle nicht öffnen: {e}")
        serial_intf_ref[0] = None

    # 2) Thread starten
    running_ref[0] = True
    t = threading.Thread(
        target=reading_process,
        daemon=True,
        args=(
            running_ref,
            readings,
            serial_intf_ref,
            last_klimet_data_ref,
            keithley_inst_ref,
            last_set_temp_ref,
            last_set_humi_ref,
            matched_entries
        )
    )
    t.start()
    read_thread_ref[0] = t


def stop_reading(
    running_ref,
    read_thread_ref,
    serial_intf_ref,
    last_set_temp_ref,
    last_set_humi_ref,
    readings,
    matched_entries
):
    if running_ref[0]:
        running_ref[0] = False
        if read_thread_ref[0]:
            read_thread_ref[0].join()
        print("\nLeseprozess gestoppt.")

        if serial_intf_ref[0]:
            serial_intf_ref[0].close()
            serial_intf_ref[0] = None
            print("Serielle Schnittstelle geschlossen.")

        # Daten speichern
        date_str = time.strftime("%d_%m_%Y_%H%M%S")  # TT_MM_JJJJ_HHMMSS
        filename = f"t_{last_set_temp_ref[0]}_rf_{last_set_humi_ref[0]}_{date_str}.txt"
        save_readings_to_file(filename, readings)

        matched_filename = f"t_{last_set_temp_ref[0]}_rf_{last_set_humi_ref[0]}_{date_str}_matched.txt"
        save_matched_entries_to_file(matched_filename, matched_entries)

    else:
        print("Leseprozess läuft nicht.")