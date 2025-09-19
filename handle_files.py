# handle_files.py

def save_readings_to_file(filename,readings):
    # print("[DEBUG] save_readings_to_file wird aufgerufen")
    # Überschriften
    headers = ["Target_t",       # Col1
               "Target_hi",       # Col2
               "Timestamp",         # Col3
               "Cahmber_T",      # Col4
               "Cahmber_H",      # Col5
               #"Klimet_Status",     # Col6
               #"Klimet_Date",       # Col7
               #"Klimet_Time",       # Col8
               #"Klimet_Pres",       # Col9
               "Klimet_T1",      # Col10
               "Klimet_T2",      # Col11
               "Klimet_T3",      # Col12
               "Klimet_T4",      # Col13
               #"Klimet_D",       # Col14
               "Klimet_H",       # Col15
               #"Klimet_StD_Pres",   # Col16
               #"Klimet_StD_Temp1",  # Col17
               #"Klimet_StD_Temp2",  # Col18
               #"Klimet_StD_Temp3",  # Col19
               #"Klimet_StD_Temp4",  # Col20
               #"Klimet_StD_DewP",   # Col21
               #"Klimet_StD_Humi"    # Col22
               ]        
    # Spaltbreite
    col_widths = [10,   # target_t
                  10,   # target_h
                  20,   # time
                  10,   # cahmber_t
                  10,   # chamber_h
                  #15,   # Klimet_s
                  #15,   # Klimet_date
                  #15,   # Klimet_time
                  #15,   # Klimet_pres
                  10,   # Klimet_t1
                  10,   # Klimet_t2
                  10,   # Klimet_t3
                  10,   # Klimet_t4
                  #10,   # Klimet_d
                  10,   # Klimet_h
                  #20,   # Width16
                  #20,   # Width17
                  #20,   # Width18
                  #20,   # Width19
                  #20,   # Width20
                  #20,   # Width21
                  #20,   # Width22
                  ]
    with open(filename, 'w', encoding='utf-8') as f:
        header_line = ";".join(f"{header:<{width}}" for header, width in zip(headers, col_widths))
        f.write(header_line + "\n")
        for entry in readings:
            line = ";".join(f"{str(value):<{width}}" for value, width in zip(entry, col_widths))
            f.write(line + "\n")
    print(f"Data successfully saved to {filename}")
    readings.clear()

def save_matched_entries_to_file(filename, matched_entries):
    # print("[DEBUG] save_matched_entries_to_file wird aufgerufen")
    # Überschriften
    headers = ["Target_T",       # Col1
               "Target_H",       # Col2
               "Timestamp",      # Col3
               "Cahmber_T",      # Col4
               "Cahmber_H",      # Col5
               "Klimet_T1",      # Col6
               "Klimet_T2",      # Col7
               "Klimet_T3",      # Col8
               "Klimet_T4",      # Col9
               "Klimet_H",       # Col10
               #"Kli_S_T1",       # Col11
               #"Kli_S_T2",       # Col12
               #"Kli_S_T3",       # Col13
               #"Kli_S_T4",       # Col14
               #"Kli_S_Hi",       # Col15
               "HMP1_To",         # Col16
               "HMP2_To",         # Col17
               "HMP3_To",         # Col18
               "HMP4_To",         # Col19
               "HMP5_To",         # Col20
               "HMP6_To",         # Col21
               "HMP1_H",         # Col22
               "HMP2_H",         # Col23
               "HMP3_H",         # Col24
               "HMP4_H",         # Col25
               "HMP5_H",         # Col26
               "HMP6_H",         # Col27
               "HMP1_Tc",         # Col28
               "HMP2_Tc",         # Col29
               "HMP3_Tc",         # Col30
               "HMP4_Tc",         # Col31
               "HMP5_Tc",         # Col32
               "HMP6_Tc",         # Col33
               "HMP1_Tc_avg", # Col29 (gleitender Mittelwert der umgerechneten Temperaturen)
               "HMP2_Tc_avg", # Col30
               "HMP3_Tc_avg", # Col31
               "HMP4_Tc_avg", # Col32
               "HMP5_Tc_avg", # Col33
               "HMP6_Tc_avg", # Col34
               "HMP1_H_avg",  # Col35 (gleitender Mittelwert der DC‑Volt×100 Werte)
               "HMP2_H_avg",  # Col36
               "HMP3_H_avg",  # Col37
               "HMP4_H_avg",  # Col38
               "HMP5_H_avg",  # Col39
               "HMP6_H_avg"   # Col40
               ]        
    # Spaltbreite
    col_widths = [10,   # Col1 target_t
                  10,   # Col2 target_h
                  20,   # Col3 time
                  10,   # Col4 cahmber_t
                  10,   # Col5 chamber_h
                  10,   # Col6 Klimet_time
                  10,   # Col7 Klimet_t1
                  10,   # Col8 Klimet_t2
                  10,   # Col9 Klimet_t3
                  10,   # Col10Klimet_t4
                  #10,   # Col11"Kli_S_T1",       # Col11
                  #10,   # Col12"Kli_S_T2",       # Col12
                  #10,   # Col13"Kli_S_T3",       # Col13
                  #10,   # Col14"Kli_S_T4",       # Col14
                  #10,   # Col15"Kli_S_Hi",       # Col15
                  7,   # Col16"HMP1_T",         # Col16
                  7,   # Col17"HMP2_T",         # Col17
                  7,   # Col18"HMP3_T",         # Col18
                  7,   # Col19"HMP4_T",         # Col19
                  7,   # Col20"HMP5_T",         # Col20
                  7,   # Col21"HMP6_T",         # Col21
                  8,   # Col22"HMP1_H",         # Col22
                  8,   # Col23"HMP2_H",         # Col23
                  8,   # Col24"HMP3_H",         # Col24
                  8,   # Col25"HMP4_H",         # Col25
                  8,   # Col26"HMP5_H",         # Col26
                  8,    # Col27"HMP6_H"         # Col27
                  8,        #"HMP1_Tc",         # Col28
                  8,        #"HMP2_Tc",         # Col29
                  8,        #"HMP3_Tc",         # Col30
                  8,        #"HMP4_Tc",         # Col31
                  8,        #"HMP5_Tc",         # Col32
                  8,        #"HMP6_Tc",         # Col33
                  8,        #    "HMP1_Tc_avg", # Col29
                  8,        #    "HMP2_Tc_avg", # Col30
                  8,        #    "HMP3_Tc_avg", # Col31
                  8,        #    "HMP4_Tc_avg", # Col32
                  8,        #    "HMP5_Tc_avg", # Col33
                  8,        #    "HMP6_Tc_avg", # Col34
                  8,        #    "HMP1_H_avg",  # Col35
                  8,        #    "HMP2_H_avg",  # Col36
                  8,        #    "HMP3_H_avg",  # Col37
                  8,        #    "HMP4_H_avg",  # Col38
                  8,        #    "HMP5_H_avg",  # Col39
                  8,        #    "HMP6_H_avg"   # Col40
                  ]
    with open(filename, 'w', encoding='utf-8') as f:
        header_line = ";".join(f"{header:<{width}}" for header, width in zip(headers, col_widths))
        f.write(header_line + "\n")
        for entry in matched_entries:
            line = ";".join(f"{str(value):<{width}}" for value, width in zip(entry, col_widths))
            f.write(line + "\n")
    print(f"Matched data successfully saved to {filename}.")
    # matched_entries.clear()
    
def save_last_lines_to_file(filename, readings, matched_entries):
    """
    Speichert die letzte Zeile von readings und matched_entries
    in einer dritten Datei 'filename'.
    """
    # Prüfen, ob überhaupt Daten vorliegen
    if not readings:
        print("Die Liste 'readings' ist leer.")
        return
    if not matched_entries:
        print("Die Liste 'matched_entries' ist leer.")
        return
    # Letzte Einträge aus jeder Liste holen
    # last_reading = readings[-1]
    last_matched_entry = matched_entries[-1]

    with open(filename, 'w', encoding='utf-8') as f:
        # Für das Format einfaches Beispiel: semikolon-getrennt
        # reading_line = ";".join(map(str, last_reading))
        matched_line = ";".join(map(str, last_matched_entry))

        f.write(
                # reading_line 
                + matched_line + "\n")

    print(f"Letzte Zeilen erfolgreich in {filename} gespeichert.")
    matched_entries.clear()