# menu_manual.py

import os
import manual_control
import read_values

def clear_screen():
    """Clears the terminal screen."""
    if os.name == 'nt':
        os.system('cls')
    else:
        os.system('clear')

def display_manual_control_menu():# Displays the manual control submenu
    print("Manual Control Menu:")
    print("1. Start Manual Mode")
    print("2. Set Target Value")
    print("3. Get Target Value")
    print("4. Get Current Value")
    print("5. Read Current Values")
    print("6. Stop Manual Mode")
    print("7. Back to Main Menu")

def handle_manual_control():      # Handles the manual control submenu
    #read_values.start_reading() # Leseprozess starten, sobald wir ins Manual Control gehen
    while True:
        clear_screen()
        display_manual_control_menu()
        try:
            choice = int(input("Your Choice: "))
            if choice == 1:
                clear_screen()
                manual_control.start_manual_mode()
                read_values.start_reading() # Leseprozess starten, sobald wir ins Manual Control gehen
                input("Press Enter to return to the Manual Control Menu...")
            elif choice == 2:
                clear_screen()
                manual_control.set_target_value()
                input("Press Enter to return to the Manual Control Menu...")
            elif choice == 3:
                clear_screen()
                manual_control.get_target_value()
                input("Press Enter to return to the Manual Control Menu...")
            elif choice == 4:
                clear_screen()
                manual_control.get_current_value()
                input("Press Enter to return to the Manual Control Menu...")
            elif choice == 5:
                # Hier war dein Read-Current-Values-Aufruf -> auskommentieren oder frei lassen
                clear_screen()
                print("Diese Funktion ist derzeit nicht belegt.")
                #manual_control.read_current_values()
                input("Press Enter to return to the Manual Control Menu...")
            elif choice == 6:
                clear_screen()
                manual_control.stop_manual_mode()
                read_values.stop_reading()  # Leseprozess stoppen, bevor wir zurückgehen
                input("Press Enter to return to the Manual Control Menu...")
            elif choice == 7:
                clear_screen()
                # auch gestoppt wird (falls man vergisst):
                read_values.stop_reading()
                break
            else:
                print("Invalid choice! Please pick a valid option.")
                input("Press Enter to try again...")
        except ValueError:
            print("Incorrect Input! Please enter a number.")
            input("Press Enter to try again...")