# main.py

import os
import menu_manual
import automatic_control
### Based on SimServ protocol example ###

def clear_screen():         # Clears the terminal screen.
    if os.name == 'nt':     # For Windows2
        os.system('cls')
    else:                   # For macOS and Linux
        os.system('clear')

def display_main_menu():
    """Displays the main menu."""
    print("Please Pick one Option:")
    print("1. Manual Control")
    print("2. Automatic Control")
    print("3. Exit")

def get_user_choice():  # Gets and validates the user choice
    try:
        choice = int(input("Your Choice: "))
        return choice
    except ValueError:
        print("Incorrect Input! Please enter a number")
        return None
    
def main():
    while True:
        clear_screen()  # Clear the screen before displaying the menu
        display_main_menu()
        choice = get_user_choice()
        if choice == 1:
            menu_manual.handle_manual_control() # Aufruf des Manual Mode
        elif choice == 2:
            clear_screen()
            automatic_control.run_table_loop()
        elif choice == 3:
            clear_screen()
            print("Exiting program...")
            break               
        elif choice is None:
            input("Press Enter to try again...")  # Pause before re-displaying menu
        else:
            break

if __name__ == "__main__":
    main()