# handle_command.py
import socket
import sys
import traceback

addr = '192.168.178.100'	# IP address of controller board
port = 2049					# port of protocol server
DELIM=b'\xb6'	            # delimiter return as ascci code
CR = b'\r'		            # carriage return as ascci code

def createSimServCmd(cmdID, *arglist):	# create valid simserv command with delimiters
	cmd = cmdID.encode('ascii')         # command ID
	cmd += DELIM + b'1'                 # Chb Id: Chamber Id Wird zugefügt!
	for arg in arglist:
		cmd += DELIM + arg.encode('ascii')
	cmd += CR
	return cmd

def showSimServData(data):	# format for output
	list = data.split(DELIM)
	i = 0
	outp = ""
	for l in list:
		i = i +1
		sys.stdout.write(l.decode())
		if i< len(list):
			sys.stdout.write('¶')

def send_command(function_id, *args):
    """Send a command to the protocol server."""
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)	# Create socket
        client_socket.connect((addr, port))		                            # connect to protocol server
        cmd = createSimServCmd(function_id, *args)      # Create and send command
        client_socket.send(cmd)
        data = client_socket.recv(512)      # Receive and display response
        client_socket.close()
        response_str = data.decode('ascii', errors='ignore')    # Convert data to a readable string
        return response_str
    except Exception as e:
        print(f"Error sending command: {e}")
        traceback.print_exc()                       # Ausgabe des vollständigen Fehlers mit Stack-Trace
        input("Press Enter to continue...")
        return ""

def send_command_silent(function_id, *args):
    client_socket = None
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   # Socket erstellen und verbinden
        client_socket.connect((addr, port))
        cmd = createSimServCmd(function_id, args)   # Befehl erstellen und senden
        client_socket.send(cmd)
        data = client_socket.recv(512)              # Antwort empfangen
        return data                                 # Rohdaten zurückgeben
    except Exception as e:
        return None
    finally:
        if client_socket:                           # Socket sicher schließen
            client_socket.close()