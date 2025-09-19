def reading_process():
    global running, readings, serial_intf, last_klimet_data, keithley_inst, keithley_buffer, last_log_time, last_set_temp, last_set_humi, matched_entries
    function_id = '11004'
    temp_id = '1'
    humi_id = '2'

    try:
        target_temp = float(last_set_temp)
        target_humi = float(last_set_humi)
    except ValueError:
        return

    keithley_inst = KeithleyInterface()

    while running:
        try:
            # Abrufen der TCP-Daten:
            response_temp = handle_command.send_command(function_id, temp_id)
            temperature = data_parsing.parse_value(response_temp)
            response_humi = handle_command.send_command(function_id, humi_id)
            humidity = data_parsing.parse_value(response_humi)
            
            # Abrufen der Klimet-Daten:
            if serial_intf is not None:
                serial_intf.send_command("AQ")
                time.sleep(0.1)
                response_line = serial_intf.read_line()
            else:
                response_line = "NoSerial"
            
            if response_line and response_line.strip():
                klimet_fields = data_parsing.parse_klimet_data(response_line, indices_to_use=[4,5,6,7,9])
            else:
                klimet_fields = []

            current_time = time.strftime("%Y-%m-%d %H:%M:%S")

            # Kombiniere Basis-Daten (ohne Keithley) in readings:
            combined_entry = [target_temp, 
                              target_humi, 
                              current_time, 
                              temperature, 
                              humidity] + klimet_fields
            readings.append(combined_entry)
            
            # Wenn neue Klimet-Daten vorliegen und Toleranzen erfüllt sind:
            if klimet_fields:
                new_device_str = ",".join(klimet_fields)
                # Hier könntest du prüfen, ob die TCP-Daten in Toleranz liegen
                if last_klimet_data and new_device_str != last_klimet_data:
                    # Es liegt ein neuer Klimet-Wert vor – starte/aktualisiere den Aufzeichnungszyklus
                    pass  # ggf. initialisiere/führe Reset durch
                last_klimet_data = new_device_str

            # --- Neuer Abschnitt: Keithley-Messung und Pufferung ---
            if keithley_inst is not None:
                raw_values = keithley_inst.measure_once()  # Liste mit 12 Strings
                # Die ersten 6: Ohm → in Temp umrechnen:
                ohm_values = [float(x) for x in raw_values[:6]]
                temp_values = [ohm2temp.ohm2temp(val) for val in ohm_values]
                # Die letzten 6: Volt, multipliziert mit 100:
                volt_values = [float(x) * 100 for x in raw_values[6:]]
                
                # Füge die Messwerte dem Puffer hinzu:
                keithley_buffer.append({
                    "ohm": ohm_values,
                    "temp": temp_values,
                    "volt": volt_values
                })
            
            # Prüfe, ob 5 Sekunden seit dem letzten Log vergangen sind:
            if time.time() - last_log_time >= 5:
                # Berechne gleitende Mittelwerte aus dem Buffer:
                if keithley_buffer:
                    n = len(keithley_buffer)
                    # Initialisiere Summenlisten (für 6 Kanäle)
                    sum_ohm = [0]*6
                    sum_temp = [0]*6
                    sum_volt = [0]*6
                    for meas in keithley_buffer:
                        for i in range(6):
                            sum_ohm[i] += meas["ohm"][i]
                            sum_temp[i] += meas["temp"][i]
                            sum_volt[i] += meas["volt"][i]
                    avg_ohm = [s/n for s in sum_ohm]
                    avg_temp = [s/n for s in sum_temp]
                    avg_volt = [s/n for s in sum_volt]
                else:
                    avg_ohm = [None]*6
                    avg_temp = [None]*6
                    avg_volt = [None]*6

                # Baue einen erweiterten Datensatz (row) für matched_entries:
                # target_temp, target_humi, timestamp, tcp_temp_str, tcp_humi_str, 
                # selected_fields etc.
                # Aktuelle Keithley-Werte (z.B. ohm_values, temp_values, volt_values)
                # und die gleitenden Mittelwerte (avg_ohm, avg_temp, avg_volt)
                # Beispiel:
                row = [
                    target_temp,
                    target_humi,
                    current_time,
                    temperature,
                    humidity
                ] + (klimet_fields if klimet_fields else []) \
                  + ohm_values + temp_values + volt_values \
                  + avg_ohm + avg_temp + avg_volt

                matched_entries.append(row)
                print("--> Neuer Datensatz (mit Mittelwerten) in matched_entries gesammelt.")
                
                # Buffer leeren und last_log_time aktualisieren:
                keithley_buffer.clear()
                last_log_time = time.time()

                # --- Überprüfung der Mittelwerte ---
                # Hier prüfst du, ob die Mittelwerte innerhalb der Toleranz liegen:
                # (z. B. für die ersten 6 Kanäle (Temp) und die zweiten 6 Kanäle (Feuchte))
                temp_within_tol = all(abs(avg - target_temp) <= 2 for avg in avg_temp if avg is not None)
                humi_within_tol = all(abs(avg - target_humi) <= 10 for avg in avg_volt if avg is not None)
                if temp_within_tol and humi_within_tol:
                    print("Gleitende Mittelwerte liegen innerhalb der Toleranz – neue Targetwerte können gefahren werden.")
                    # Hier setzt du z. B. last_set_temp und last_set_humi auf neue Sollwerte
                    # oder rufst eine Funktion zum Aktualisieren auf.
            
            # Ausgabe zur Kontrolle
            print(f"\033[10;0HTemperatur: {temperature}, rel. Feuchte: {humidity}", end="", flush=True)
            time.sleep(1)
        except Exception as e:
            print(f"Error in reading_process: {e}")
            break

    if keithley_inst is not None:
        keithley_inst.close()
        keithley_inst = None