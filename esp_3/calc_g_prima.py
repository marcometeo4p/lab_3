from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import funzioni

arr_l=[0.853,0.880,0.661]
sigma_l=1e-3

print("Cartella in cui si trova Python ora:", Path.cwd())

# Se le cartelle l1, l2, l3 sono dentro 'esp_3', usa questo percorso:
base_dir = Path('./esp_3') if Path('./esp_3').exists() else Path('.')

file_l1 = sorted((base_dir / 'l1').rglob('*.csv'))[:8]
file_l2 = sorted((base_dir / 'l2').rglob('*.csv'))
file_l2 = file_l2[:4] + file_l2[5]+ file_l2[6]+ file_l2[8]

file_l3 = sorted((base_dir / 'l3').rglob('*.csv'))
file_l3=file_l3[:1]+file_l3[:2]

print(f"Trovati per l_1 ({len(file_l1)}): {file_l1}")
print(f"Trovati per l_2 ({len(file_l2)}): {file_l2}")
print(f"Trovati per l_3 ({len(file_l3)}): {file_l3}")

soglia_l1=[-0.07,-0.035,-0.035,-0.033,-0.08,-0.08,-0.08,-0.08]
soglia_l2=[-0.08,-0.08,-0.075,-0.06,-0.04,-0.04,0.075]
soglia_l3=[0.065,0.055,0.065,0.065,0.06,0.06,0.06,0.06,0.6]

for f in file_l1:
    funzioni.misura_g_pendolante(f,lunghezza=)