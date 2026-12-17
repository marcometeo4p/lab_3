import matplotlib.pyplot as plt
import numpy as np
from scipy import constants, fft

# ==========================================
# 1. APERTURA FILE E LETTURA DATI 

# ==========================================
name = ["dati/data1.txt","dati/data2.txt","dati/data3.txt"]
# name = "dati/data2.txt"
# name = "dati/data3.txt"

samplerate = 44100
for i, n in enumerate(name):
  with open(n, "r") as data:
    datax = []
    datay = []
    for line in data:
      if line.strip():  # Evita errori su eventuali righe vuote
        p = line.split()
        datax.append(float(p[0]))
        datay.append(float(p[1]))


    # Convertiamo in array NumPy per facilitare i calcoli successivi
    times = np.array(datax)
    datamono = np.array(datay)

    print(f"Samplerate: {samplerate} Hz")
    print(f"Numero di campioni: {len(times)}")

    # ==========================================
    # 2. PLOT DELLA WAVEFORM 
    # ==========================================
    plt.figure(1, figsize=(10, 5))
    plt.title(f"Waveform - {n}")
    plt.xlabel("Tempo (s)")
    plt.ylabel("Ampiezza (u.a.)")
    #plt.xlim(0,0.5)
    plt.plot(times, datamono, color="blue")
    plt.savefig(f"Dati_{i+1}-Wf.png")
    plt.grid(True)

    # ==========================================
    # 3. CALCOLO DELLA FFT 
    # ==========================================
    # Usiamo rfft perché il segnale nel tempo è reale
    datafft = fft.rfft(datamono)
    #crea le frequenze associate alla sopra
    fftfreq = fft.rfftfreq(len(datamono), 1.0 / samplerate)

    # Calcolo delle 4 grandezze richieste
    potenza = np.abs(datafft) ** 2
    fase = np.angle(datafft)
    parte_reale = datafft.real
    parte_immaginaria = datafft.imag

    # ==========================================
    # 4. PLOT DELLO SPETTRO IN FREQUENZA 
    # ==========================================
    fig, axs = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle(f"Analisi FFT - {n}", fontsize=14)

    # Potenza
    axs[0, 1].plot(fftfreq, potenza, color="red")
    axs[0, 1].set_title("Spettro di Potenza")
    axs[0, 1].set_xlabel("Frequenza (Hz)")
    axs[0, 1].set_ylabel("Potenza (u.a.)")
    axs[0, 1].grid(True)
    #axs[0,1].set_xlim(0,750)

    # Fase
    axs[0, 0].plot(fftfreq, fase, color="green")
    axs[0, 0].set_title("Fase")
    axs[0, 0].set_xlabel("Frequenza (Hz)")
    axs[0, 0].set_ylabel("Fase (rad)")
    axs[0, 0].grid(True)

    # Parte Reale
    axs[1, 0].plot(fftfreq, parte_reale, color="blue")
    axs[1, 0].set_title("Parte Reale")
    axs[1, 0].set_xlabel("Frequenza (Hz)")
    axs[1, 0].set_ylabel("Ampiezza - Re (u.a.)")
    axs[1, 0].grid(True)

    # Parte Immaginaria
    axs[1, 1].plot(fftfreq, parte_immaginaria, color="purple")
    axs[1, 1].set_title("Parte Immaginaria")
    axs[1, 1].set_xlabel("Frequenza (Hz)")
    axs[1, 1].set_ylabel("Ampiezza - Im (u.a.)")
    axs[1, 1].grid(True)
    #axs[1,1].set_xlim(0,750)


    plt.tight_layout()
    plt.savefig(f"Dati_{i+1}fft.png")
    plt.close()

    #syndata=fft.irfft()