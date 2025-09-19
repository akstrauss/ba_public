# Berechnet die Ohm Werte nach Pt100 Formel DIN EN 60751
import numpy as np
import math
from scipy.optimize import fsolve

def ohm2temp(ohm):
    A = 3.9083e-3  # C^-1
    B = -5.775e-7  # C^2
    C = -4.183e-12 # C^-4
    R0 = 100        # Ohm
    
    if ohm >= R0:
        discriminant = A**2 - (4 * B * (1 - (ohm / R0)))
        if discriminant < 0:
            raise ValueError("Kein reeller Temperaturwert gefunden")
        
        denominator_1 = -A + np.sqrt(discriminant)
        denominator_2 = -A - np.sqrt(discriminant)
        numerator = 2 * B
        
        temp_1 = denominator_1 / numerator
        temp_2 = denominator_2 / numerator
        
        temp = temp_1 if temp_1 >= 0 else temp_2
    else:
        equation = lambda temp: R0 * (1 + A * temp + B * temp**2 + C * (temp - 100) * temp**3) - ohm
        temp = fsolve(equation, -30)[0]  # Startwert -30°C

    truncated_temp = math.trunc(temp * 1000) / 1000
    # print(f"Temperatur: {temp:.3f} °C")
    return truncated_temp