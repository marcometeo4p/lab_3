from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import funzioni

arr_l=[0.853,0.880,0.673]
sigma_l=1e-3

print("Cartella in cui si trova Python ora:", Path.cwd())

# Se le cartelle l1, l2, l3 sono dentro 'esp_3', usa questo percorso:
base_dir = Path('./esp_3') if Path('./esp_3').exists() else Path('.')

file_l1 = sorted((base_dir / 'l1').rglob('*.csv'))[:8]
file_l1=file_l1[:3]+file_l1[4:]
file_l2 = sorted((base_dir / 'l2').rglob('*.csv'))
file_l2 = file_l2[:4] + [file_l2[5]]+ [file_l2[6]]+ [file_l2[8]]

file_l3 = sorted((base_dir / 'l3').rglob('*.csv'))
file_l3=file_l3[:2]+file_l3[3:]

print(f"Trovati per l_1 ({len(file_l1)}): {file_l1}")
print(f"Trovati per l_2 ({len(file_l2)}): {file_l2}")
print(f"Trovati per l_3 ({len(file_l3)}): {file_l3}")

#soglia_l1=[-0.07,-0.035,-0.035,-0.033,-0.08,-0.08,-0.08,-0.08]
soglia_l1=[-0.07,-0.035,-0.035,-0.08,-0.08,-0.08,-0.08]
soglia_l2=[-0.08,-0.08,-0.075,-0.06,-0.04,-0.04,0.075]
soglia_l3=[0.065,0.055,0.065,0.065,0.06,0.06,0.06,0.06,0.06]

gruppi = [
    ('l1', file_l1, arr_l[0], soglia_l1, 'tab:blue'),
    ('l2', file_l2, arr_l[1], soglia_l2, 'tab:orange'),
    ('l3', file_l3, arr_l[2], soglia_l3, 'tab:green'),
]

ris = {}  # Dizionario vuoto fuori dal ciclo per salvare tutti i gruppi
for ll, files, l, soglie, colore in gruppi:
    ris[ll] = []  # Crea una lista vuota per il gruppo corrente ('l1', 'l2' o 'l3')   
    for f, soglia in zip(files, soglie):
        print(f'---- file: {f} ----------------------')
        r = funzioni.misura_g_pendolante(f, lunghezza=l, soglia=soglia)
        ris[ll].append(r)


# Esempio per vedere i risultati del primo gruppo:

# Costruisce una tabella ordinata con tutti i risultati
righe = []
for ll, files, l, soglie, colore in gruppi:
    for f, r in zip(files, ris[ll]):
        righe.append({
            "Gruppo": ll,
            "Lunghezza (m)": l,
            "File": Path(f).name,
            "Finestre": r["num_finestre"],
            "T_medio (s)": r["T_medio"],
            "T_err (s)": r["T_err"],
            "g (m/s²)": r["g"],
            "g_err (m/s²)": r["g_err"],
        })

df_ris = pd.DataFrame(righe)

riepilogo_gruppi, g_tot, g_tot_err = funzioni.stampa_e_salva_riepilogo(df_ris, gruppi, percorso_txt=base_dir / "riepilogo_g_pendolo.txt")

funzioni.disegna_confronto_g(
    df_ris=df_ris,
    gruppi=gruppi,
    riepilogo_gruppi=riepilogo_gruppi,
    g_tot=g_tot,
    g_tot_err=g_tot_err,
    percorso_png=base_dir / "confronto_g_pendolo.png")
funzioni.disegna_g_singole(
    df_ris=df_ris,
    gruppi=gruppi,
    riepilogo_gruppi=riepilogo_gruppi,
    )
funzioni.disegna_g_medie(
    gruppi=gruppi,
    riepilogo_gruppi=riepilogo_gruppi,
    g_tot=g_tot,
    g_tot_err=g_tot_err,
    )