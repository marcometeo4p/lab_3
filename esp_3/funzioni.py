import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

def graf(file: Path):
    df = pd.read_csv(file, skiprows=2, names=['Sequence', 'Volt'], usecols=[0,1])   
    plt.figure(figsize=(20, 10))
    plt.plot(df['Sequence'], df['Volt'], color='orange')
    plt.xlabel('Sequence')
    plt.ylabel('Volt')    
    # .stem prende solo 'NewFile9' (senza 'esp_3\l3\' e senza '.csv')
    plt.title(file.stem)    
    # .with_suffix('.png') salva direttamente 'esp_3\l3\NewFile9.png'
    plt.grid(True)
    plt.savefig(file.with_suffix('.png'), bbox_inches='tight')
    plt.close()


def misura_g_pendolante(nome_file:str,lunghezza:float=0.5,sigma_l:float=0.001, soglia:float=0.065):
    # 1. Legge i metadati temporali dalla seconda riga del file
    T_att=2*np.pi*np.sqrt(lunghezza/9.81)  # usa 'lunghezza' coerente con il parametro
    meta = pd.read_csv(nome_file, nrows=1)
    t_start = float(meta['Start'].iloc[0])      # Istante iniziale (Start)
    dt = float(meta['Increment'].iloc[0])       # Passo di campionamento (Increment)

    # 2. Legge i campioni (Sequence e Volt) e ricostruisce il tempo di ogni punto
    df = pd.read_csv(nome_file, skiprows=2, names=['Sequence', 'Volt'], usecols=[0, 1])
    df['Tempo_s'] = t_start + df['Sequence'] * dt
    # L'incertezza sulla differenza tra due istanti campionati è sqrt(2) volte
    # l'incertezza uniforme del singolo istante.
    err_osc=dt/np.sqrt(6)
    # 3. Individua le finestre ignorando nuovi inizi per T_att / 10 dopo il primo rilevato
    sotto_soglia = df['Volt'] < soglia
    fronte_discesa = sotto_soglia & (~sotto_soglia.shift(1, fill_value=False))

    indici_candidati = df.index[fronte_discesa]
    indici_finestre = []
    ultimo_t = None
    dead_time = T_att / 10

    for idx in indici_candidati:
        t_corr = df.loc[idx, 'Tempo_s']
        if ultimo_t is None or (t_corr - ultimo_t) >= dead_time:
            indici_finestre.append(idx)
            ultimo_t = t_corr

    # Estrae solo i campioni di inizio finestra validi
    finestre = df.loc[indici_finestre].copy()

    # 4. Calcola la distanza in campioni (Delta_n) e in secondi (Delta_t = Delta_n * dt)
    finestre['Delta_n'] = finestre['Sequence'].diff()
    finestre['Delta_t_s'] = finestre['Delta_n'] * dt

    print(f"Passo di campionamento (Increment): {dt} s (f_s = {1/dt:.1f} Hz)")
    print(f"Numero totale di finestre rilevate: {len(finestre)}\n")
    if len(finestre)<=4:
        RuntimeWarning('Numero di finestre rilevate insufficienti')
        # raise ValueError('Numero di finestre rilevate insufficienti')
    print(finestre[['Sequence', 'Tempo_s', 'Delta_n', 'Delta_t_s']].head(10).to_string(index=False))

    semi_periodi = finestre['Delta_t_s'].dropna()

    # Somma ogni semi-periodo con il precedente per ottenere i periodi completi
    periodi_completi = semi_periodi.rolling(window=2).sum().dropna()
    print(f"Numero totale di periodi validi: {len(periodi_completi)}\n")
    T_medio = periodi_completi.mean()
    # Nota: poiché i campioni sono correlati a due a due, il numero di gradi di libertà effettivi è circa N/2
    T_sdom = periodi_completi.std(ddof=1) / np.sqrt(len(periodi_completi) / 2)
    T_err=np.sqrt(T_sdom**2 + err_osc**2)#SOMMA IN QUADRATURA CON LA dt PIATTA


    print(f"\nSemi-periodo medio (T/2): {semi_periodi.mean():.4f} s")
    print(f"SDOM petiodo : {T_sdom}")
    print(f"Periodo completo medio (T): {T_medio:.4f} ± {T_err:.4f} s")
    g=4*np.pi**2*lunghezza/T_medio**2
    g_err = g * np.sqrt((2*T_err / T_medio)**2 + (sigma_l/lunghezza)**2)
    print(f"Accelerazione di gravità stimata: g = {g:.4f} ± {g_err:.4f} m/s²")
    return {"T_medio": T_medio, "T_err": T_err, "g": g, "g_err": g_err, "num_finestre": len(finestre)}