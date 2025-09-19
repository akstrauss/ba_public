#manual_control.py

import handle_command
import read_values

def start_manual_mode(): # Simulates starting the device
    #print("Manual Mode Started.")
    function_id = '14001'
    function_mode = '1'
    #print("Function Number:", function_id)
    #print("Function Mode:", function_mode)
    handle_command.send_command(function_id, '1', function_mode)

def set_target_value():  # Simulates setting target value
    print("Set Target Value!")
    function_id = '11001'
    temp_id = '1'
    humi_id = '2'
    print("Function Number:", function_id)
    set_temp = input("Please enter wished Temperatur:")
    set_humi = input("Please enter wished Humidity:")
    handle_command.send_command(function_id, temp_id, set_temp)
    handle_command.send_command(function_id, humi_id, set_humi)
    read_values.last_set_temp = set_temp        # WICHTIG: Globale Variablen aktualisieren
    read_values.last_set_humi = set_humi
    
def get_target_value():  # Simulates getting target value
    print("Get Target Value!")
    function_id = '11002'
    temp_id = '1'
    humi_id = '2'
    print("Function Number:", function_id)
    handle_command.send_command(function_id, temp_id)
    handle_command.send_command(function_id, humi_id)

def get_current_value():  # Simulates getting target value
    print("Get Current Value!")
    function_id = '11004'
    temp_id = '1'
    humi_id = '2'
    print("Function Number:", function_id)
    handle_command.send_command(function_id, temp_id)
    handle_command.send_command(function_id, humi_id)

def read_current_values():
    #read_values.read_menu()
    pass
    
def stop_manual_mode(): # Simulates stoping the device
    print("Manual Mode Stopped!")
    function_id = '14001'
    function_mode = '0'
    print("Function Number:", function_id)
    print("Function Mode:", function_mode)
    handle_command.send_command(function_id, '1', function_mode)