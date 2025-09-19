# data_parsing.py

def parse_value(response_str):      # Dient zum Entkoppeln vom TCP-Gerät
    value = response_str.strip()
    if value and value[0] == '1':
        value = value[1:]
    return value.strip()

def parse_klimet_data(line, indices_to_use=None):
    """
    Zerlegt die Antwort von KlimetA30I in einzelne Felder und gibt nur die gewünschten Indizes zurück.
    indices_to_use: z. B. [2,3,5,6] => nur die Felder 2,3,5,6 oder None => gibt alle Felder zurück (default)
    """
    tokens = line.split(',')
    tokens = [t.strip() for t in tokens]
    if indices_to_use is None:
        # Wenn nichts angegeben, liefere alle Spalten
        return tokens
    else:
        # Nimm nur die Felder, deren Index in indices_to_use steht
        return [tokens[i] for i in range(len(tokens)) if i in indices_to_use]