import time
import ohm2temp

stability_counter = 0   # Modulweiter Zähler
MATCH_THRESHOLD = 1

def check_and_save_if_conditions_met(
    old_klimet_str, new_klimet_str,    # Vergleich alter und neuer Klimet-Datensätze
    tcp_temp_str, tcp_humi_str,        # TCP-Messwerte als Strings
    timestamp,                         # Zeitstempel
    last_set_temp, last_set_humi,        # Sollwerte als Strings
    matched_entries,                   # Liste, in die der Datensatz geschrieben wird
    keithley=None
):
    global stability_counter, MATCH_THRESHOLD
    if not old_klimet_str:
        return False
    if new_klimet_str.strip() == old_klimet_str.strip():
        return False

    try:
        target_temp = float(last_set_temp)
        target_humi = float(last_set_humi)
        current_temp = float(tcp_temp_str)
        current_humi = float(tcp_humi_str)
    except ValueError:
        return False

    in_temp_tol = abs(current_temp - target_temp) <= 2
    in_humi_tol = abs(current_humi - target_humi) <= 10

    if (current_temp < 10 and in_temp_tol) or (current_temp >= 10 and in_temp_tol and in_humi_tol):
        stability_counter += 2
        print(f"[DEBUG] Stabilitätszähler: {stability_counter}")
        if stability_counter >= MATCH_THRESHOLD:
            tokens = new_klimet_str.split(",")
            selected_fields = []
            try:
                selected_fields.append(tokens[0])  # temp1
                selected_fields.append(tokens[1])  # temp2
                selected_fields.append(tokens[2])  # temp3
                selected_fields.append(tokens[3])  # temp4
                selected_fields.append(tokens[4])  # relative Feuchte
            except IndexError:
                print("Klimet-Datensatz hat zu wenige Felder, kann nicht alle Parameter auslesen.")
                return False

            keithley_values = []
            keithley_values_temps = []
            if keithley is not None:
                keithley_values = keithley.measure_once()  # Erwartet 12 Werte
                keithley_values_temps = [ohm2temp.ohm2temp(float(x)) for x in keithley_values[:6]]
            
            row = [last_set_temp, last_set_humi, timestamp, tcp_temp_str, tcp_humi_str] + \
                  selected_fields + keithley_values + keithley_values_temps

            if row in matched_entries:
                return False

            matched_entries.append(row)
            print("--> NEUER Datensatz in matched_entries (conditions) gesammelt.")
            stability_counter = 0

            # Hier können ggf. neue Zielwerte gesetzt werden
            return True
    else:
        if stability_counter > 0:
            print("[DEBUG] Messwert außerhalb der Toleranz – Zähler wird zurückgesetzt.")
        stability_counter = 0

    return False