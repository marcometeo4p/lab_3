import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import warnings
g_pg=9.80314
def graf(file: Path):
    meta = pd.read_csv(file, nrows=1)
    t_start = float(meta['Start'].iloc[0])      # Istante iniziale (Start)
    dt = float(meta['Increment'].iloc[0])       # Passo di campionamento (Increment)
    
    df = pd.read_csv(file, skiprows=2, names=['Sequence', 'Volt'], usecols=[0,1])
    df['Tempo_s'] =df['Sequence'] * dt   
    plt.figure(figsize=(20, 10))
    plt.plot(df['Tempo_s'], df['Volt'], color='orange')
    plt.xlabel('tempo [s]')
    plt.ylabel('Volt')    
    # .stem prende solo 'NewFile9' (senza 'esp_3\l3\' e senza '.csv')
    #plt.title(file.stem)    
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
    err_osc=dt/np.sqrt(6)
    # 3. Individua le finestre ignorando nuovi inizi per T_att / 10 dopo il primo rilevato
    sotto_soglia = df['Volt'] < soglia
    fronte_discesa = sotto_soglia & (~sotto_soglia.shift(1, fill_value=False))

    indici_candidati = df.index[fronte_discesa]
    indici_finestre = []
    ultimo_t = None
    dead_time = T_att / 6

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
        warnings.warn("Numero di finestre rilevate insufficienti", RuntimeWarning)# raise ValueError('Numero di finestre rilevate insufficienti')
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
    print(f"SDOM periodo : {T_sdom}")
    print(f"Periodo completo medio (T): {T_medio:.4f} ± {T_err:.4f} s")
    g=4*np.pi**2*lunghezza/T_medio**2
    g_err = g * np.sqrt(4*(T_err / T_medio)**2 + (sigma_l/lunghezza)**2) # OCCHIO
    print(f"Accelerazione di gravità stimata: g = {g:.4f} ± {g_err:.4f} m/s²")
    return {"T_medio": T_medio, "T_err": T_err, "g": g, "g_err": g_err, "num_finestre": len(finestre)}


def stampa_e_salva_riepilogo(df_ris: pd.DataFrame, gruppi: list, percorso_txt: Path = Path("riepilogo_g_pendolo.txt")):
    righe_txt = []

    # Riepilogo misura per misura
    righe_txt.append("=== RIEPILOGO MISURE ===")
    for _, row in df_ris.iterrows():
        righe_txt.append(
            f"[{row['Gruppo']} | l={row['Lunghezza (m)']:.3f} m] "
            f"{row['File']:<15} | finestre: {int(row['Finestre']):2d} | "
            f"T = {row['T_medio (s)']:.4f} ± {row['T_err (s)']:.4f} s | "
            f"g = {row['g (m/s²)']:.4f} ± {row['g_err (m/s²)']:.4f} m/s²"
        )

    # Media pesata (con pesi 1 / sigma^2) e relativa incertezza per ciascun gruppo
    righe_txt.append("\n=== MEDIA PESATA PER LUNGHEZZA ===")
    riepilogo_gruppi = []
    for ll, _, l, _, _ in gruppi:
        sub = df_ris[df_ris["Gruppo"] == ll]
        w = 1.0 / (sub["g_err (m/s²)"] ** 2)
        g_wmean = np.sum(w * sub["g (m/s²)"]) / np.sum(w)
        g_werr = np.sqrt(1.0 / np.sum(w))
        riepilogo_gruppi.append({
            "Gruppo": ll,
            "l (m)": l,
            "N_misure": len(sub),
            "g_media_pesata": g_wmean,
            "err_g_media_pesata": g_werr,
        })
        righe_txt.append(
            f"{ll} (l = {l:.3f} m, N = {len(sub)}): "
            f"g = {g_wmean:.4f} ± {g_werr:.4f} m/s²"
        )

    # Stima combinata su tutte le misure
    w_tot = 1.0 / (df_ris["g_err (m/s²)"] ** 2)
    g_tot = np.sum(w_tot * df_ris["g (m/s²)"]) / np.sum(w_tot)
    g_tot_err = np.sqrt(1.0 / np.sum(w_tot))
    righe_txt.append(f"\nStima combinata totale: g = {g_tot:.4f} ± {g_tot_err:.4f} m/s²")
    righe_txt.append(f"Riferimento: g = {g_pg:.4f} m/s²")
    righe_txt.append(f"Scarto dalla stima combinata: {np.abs(g_tot - g_pg):.4f} m/s²")
    righe_txt.append(fr"Scarto dalla stima combinata: {np.abs((g_tot - g_pg)/g_tot_err):.4f}$\sigma$")

    # Unisce, stampa a schermo e salva su file
    testo_riepilogo = "\n".join(righe_txt)
    print("\n" + testo_riepilogo)

    percorso_txt = Path(percorso_txt)
    percorso_txt.write_text(testo_riepilogo + "\n", encoding="utf-8")
    print(f"\nRiepilogo salvato in: {percorso_txt.resolve()}")

    return riepilogo_gruppi, g_tot, g_tot_err

def disegna_confronto_g(
    df_ris: pd.DataFrame,
    gruppi: list,
    riepilogo_gruppi: list,
    g_tot: float,
    g_tot_err: float,
    percorso_png: Path = Path("esp_3/confronto_g_pendolo.png"),
):
    fig, (ax_main, ax_grp) = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw={"width_ratios": [2.4, 1]})

    # Pannello sinistro: ogni singola acquisizione in sequenza
    offset = 0
    ticks_pos = []
    ticks_lbl = []

    for ll, files, l, soglie, colore in gruppi:
        sub = df_ris[df_ris["Gruppo"] == ll].reset_index(drop=True)
        x = np.arange(len(sub)) + offset

        ax_main.errorbar(x, sub["g (m/s²)"], yerr=sub["g_err (m/s²)"], fmt="o", color=colore,
                         ecolor=colore, elinewidth=1.5, capsize=4, label=f"{ll} (l = {l:.3f} m)")

        # Linea orizzontale della media pesata del gruppo sul suo intervallo di misure
        g_grp = [d["g_media_pesata"] for d in riepilogo_gruppi if d["Gruppo"] == ll][0]
        ax_main.hlines(g_grp, x[0] - 0.35, x[-1] + 0.35, colors=colore, linestyles="--", linewidth=1.5)

        ticks_pos.extend(x)
        ticks_lbl.extend([" "] * len(sub))  # [f"{ll}:{Path(f).stem}" for f in files])
        offset += len(sub)

    ax_main.axhline(g_pg, color="black", linestyle=":", linewidth=1.5, label=f"Riferimento ({g_pg:.4f} m/s²)")
    ax_main.set_xticks(ticks_pos)
    ax_main.set_xticklabels(ticks_lbl, rotation=45, ha="right", fontsize=9)
    ax_main.set_ylabel("g (m/s²)")
    ax_main.set_title("Stima di g per singola acquisizione")
    ax_main.grid(True, linestyle="--", alpha=0.4)
    ax_main.legend(loc="best", fontsize=9)

    # Pannello destro: confronto diretto tra le medie pesate dei tre gruppi e totale
    df_grp = pd.DataFrame(riepilogo_gruppi)
    x_grp = np.arange(len(df_grp) + 1)
    y_grp = list(df_grp["g_media_pesata"]) + [g_tot]
    err_grp = list(df_grp["err_g_media_pesata"]) + [g_tot_err]
    colori_grp = [c for _, _, _, _, c in gruppi] + ["dimgray"]
    labels_grp = [f"{r['Gruppo']}\n(l={r['l (m)']:.3f}m)" for _, r in df_grp.iterrows()] + ["Totale"]

    for i in range(len(x_grp)):
        ax_grp.errorbar(x_grp[i], y_grp[i], yerr=err_grp[i], fmt="s", color=colori_grp[i],
                        ecolor=colori_grp[i], elinewidth=2, capsize=5, markersize=7)

    ax_grp.axhline(g_pg, color="black", linestyle=":", linewidth=1.5, label="9.803 m/s²")
    ax_grp.set_xticks(x_grp)
    ax_grp.set_xticklabels(labels_grp, fontsize=9)
    ax_grp.set_ylabel("g media pesata (m/s²)")
    ax_grp.set_title("medie pesate")
    ax_grp.grid(True, linestyle="--", alpha=0.4)
    ax_grp.legend(loc="best", fontsize=9)

    plt.tight_layout()
    plt.savefig(Path(percorso_png), dpi=150, bbox_inches="tight")
    plt.show()

def disegna_g_singole(
    df_ris: pd.DataFrame,
    gruppi: list,
    riepilogo_gruppi: list,
    percorso_png: Path = Path("esp_3/confronto_g_singole.png"),
):
    fig, ax_main = plt.subplots(figsize=(10.5, 6))

    offset = 0
    ticks_pos = []
    ticks_lbl = []

    for ll, files, l, soglie, colore in gruppi:
        sub = df_ris[df_ris["Gruppo"] == ll].reset_index(drop=True)
        x = np.arange(len(sub)) + offset

        ax_main.errorbar(
            x, sub["g (m/s²)"], yerr=sub["g_err (m/s²)"], fmt="o", color=colore,
            ecolor=colore, elinewidth=1.5, capsize=4, label=rf"$\ell_{{{ll[1:]}}}$ ($\ell = {l:.3f}$ m)")

        # Linea orizzontale della media pesata del gruppo sul suo intervallo di misure
        g_grp = [d["g_media_pesata"] for d in riepilogo_gruppi if d["Gruppo"] == ll][0]
        ax_main.hlines(g_grp, x[0] - 0.35, x[-1] + 0.35, colors=colore, linestyles="--", linewidth=1.5)

        ticks_pos.extend(x)
        ticks_lbl.extend([" "] * len(sub))  # [f"{ll}:{Path(f).stem}" for f in files])
        offset += len(sub)

    ax_main.axhline(g_pg, color="black", linestyle=":", linewidth=1.5, label=f"Riferimento ({g_pg:.3f} m/s²)")
    ax_main.set_xticks(ticks_pos)
    ax_main.set_xticklabels(ticks_lbl, rotation=45, ha="right", fontsize=9)
    ax_main.set_ylabel("g (m/s²)")
    #ax_main.set_title("Stima di g per singola acquisizione")
    ax_main.grid(True, linestyle="--", alpha=0.4)
    ax_main.legend(loc="best", fontsize=9)

    plt.tight_layout()
    plt.savefig(Path(percorso_png), dpi=150, bbox_inches="tight")
    plt.show()


def disegna_g_medie(
    gruppi: list,
    riepilogo_gruppi: list,
    g_tot: float,
    g_tot_err: float,
    percorso_png: Path = Path("esp_3/confronto_g_medie🐙🦂🦚.png"),
):
    fig, ax_grp = plt.subplots(figsize=(6, 10))

    df_grp = pd.DataFrame(riepilogo_gruppi)
    x_grp = np.arange(len(df_grp) + 1)
    y_grp = list(df_grp["g_media_pesata"]) + [g_tot]
    err_grp = list(df_grp["err_g_media_pesata"]) + [g_tot_err]
    colori_grp = [c for _, _, _, _, c in gruppi] + ["dimgray"]
    labels_grp = [
        rf"$\ell_{{{i+1}}} = {r['l (m)']:.3f}$ $m$)" for i, (_, r) in enumerate(df_grp.iterrows())] + ["Totale"]

    for i in range(len(x_grp)):
        ax_grp.errorbar(
            x_grp[i], y_grp[i], yerr=err_grp[i], fmt="s", color=colori_grp[i],
            ecolor=colori_grp[i], elinewidth=2, capsize=5, markersize=7
        )

    ax_grp.axhline(g_pg, color="black", linestyle=":", linewidth=1.5, label=f"9.803 m/s²")
    ax_grp.set_xticks(x_grp)
    ax_grp.set_xticklabels(labels_grp, fontsize=9)
    ax_grp.set_ylabel("g media pesata (m/s²)")
    #ax_grp.set_title("Medie pesate")
    ax_grp.grid(True, linestyle="--", alpha=0.4)
    ax_grp.legend(loc="best", fontsize=9)

    plt.tight_layout()
    plt.savefig(Path(percorso_png), dpi=150, bbox_inches="tight")
    plt.show()
