import matplotlib.pyplot as plt
import numpy as np
from scipy import constants, fft
name = ["dati/data1.txt","dati/data2.txt","dati/data3.txt"]
name =name[0]
# name = "dati/data2.txt"
# name = "dati/data3.txt"
# for n in name:
samplerate = 44100
with open("dati/data1.txt", "r") as data:
        datax = []
        datay = []
        for line in data:
            p = line.split()
            datax.append(float(p[0]))
            datay.append(float(p[1]))
# Usiamo rfft perché il segnale nel tempo è reale
# Convertiamo in array NumPy per facilitare i calcoli successivi
times = np.array(datax)
datamono = np.array(datay)

print(f"Samplerate: {samplerate} Hz")
print(f"Numero di campioni: {len(times)}")
datafft = fft.rfft(datamono)
#crea le frequenze associate alla sopra
fftfreq = fft.rfftfreq(len(datamono), 1.0 / samplerate)

# ==========================================
# 2. RI-SINTESI CON IRFFT 
# ==========================================
# Ricostruisce il segnale originale usando tutti i coefficienti
syntdata = fft.irfft(datafft, n=len(times))
N=len(times)


# ==========================================
# 3. MASCHERAMENTO DEL RUMORE E RI-SINTESI
# ==========================================
# Creiamo una copia dei coefficienti per non sovrascrivere l'originale
datafft_cut = datafft.copy()

# ESEMPIO DI MASCHERAMENTO (sostituisci f_rumore con la frequenza letta dal grafico):
# Poniamo a zero i coefficienti attorno al picco del rumore sinusoidale
inf = 400.0  # <-- INSERISCI QUI LA FREQUENZA DEL RUMORE DEL TUO FILE
sup = 700.0  # Finestra in Hz attorno al picco da azzerare
tolleranza=5.0

#maschera = np.abs(fftfreq - f_rumore) < tolleranza
maschera=(fftfreq<inf) | (fftfreq>sup)
#maschera =fftfreq>sup
datafft_cut[maschera] = 0

# Ri-sintetizziamo il segnale filtrato con irfft
syntdata_filtrato = fft.irfft(datafft_cut, n=len(times))

# ==========================================
# 4. RI-SINTESI CON SENI E COSENI 
# ==========================================
# Formula della   x(t) = A_0 + 2 * sum( A_k * cos(2 * pi * f_k * t + phi_k) )
# Nota: dividiamo i moduli di rfft per N per avere le ampiezze fisiche corrette

A = np.abs(datafft_cut) / N
phi = np.angle(datafft_cut)

# Prendiamo solo gli indici delle frequenze non nulle (dove A > soglia) per velocizzare il calcolo
indici_attivi = np.where(A > 1e-4)[0]

# Creiamo un asse dei tempi per il plot (ad es. i primi 0.05s per vedere bene l'onda)
t_plot = times#[times < 0.05]
x_manuale = np.zeros_like(t_plot)

for k in indici_attivi:
  if k == 0:
    x_manuale += A[0]  # Termine continuo A_0 (f = 0 Hz)
  else:
    # fftfreq[k] corrisponde già a k * f_0
    x_manuale += 2 * A[k] * np.cos(2 * np.pi * fftfreq[k] * t_plot + phi[k])

# ==========================================
# 5. CONFRONTO GRAFICO E SALVATAGGIO 
# ==========================================
plt.figure(figsize=(12, 6))
plt.plot(t_plot,datamono[: len(t_plot)],label="Originale (con rumore)",alpha=0.5,color="gray")
plt.plot(t_plot,syntdata_filtrato[: len(t_plot)],label="Filtrato (irfft)",color="blue",linewidth=2)
plt.plot(t_plot,x_manuale,"--",label="Filtrato (somma coseni)",color="red",linewidth=1.5)
plt.title(f"Confronto Ri-sintesi - {name}")
plt.xlabel("Tempo (s)")
plt.ylabel("Ampiezza (u.a.)")
plt.legend(title=f"{inf}<f<{sup}")
plt.xlim(0,0.15)
plt.grid(True)
plt.savefig("sint_masc_1.png")
plt.show()

# Salvataggio su file di testo come mostrato nella 
with open("./" + name + "_syntetized.txt", "w") as txt_file:
  for i in range(N):
    txt_file.write(f"{times[i]}\t{syntdata_filtrato[i]}\n")
#===============================================================================
name =name[1]
# name = "dati/data2.txt"
# name = "dati/data3.txt"
# for n in name:
samplerate = 44100
with open("dati/data2.txt", "r") as data:
        datax = []
        datay = []
        for line in data:
            p = line.split()
            datax.append(float(p[0]))
            datay.append(float(p[1]))
# Usiamo rfft perché il segnale nel tempo è reale
# Convertiamo in array NumPy per facilitare i calcoli successivi
times = np.array(datax)
datamono = np.array(datay)

print(f"Samplerate: {samplerate} Hz")
print(f"Numero di campioni: {len(times)}")
datafft = fft.rfft(datamono)
#crea le frequenze associate alla sopra
fftfreq = fft.rfftfreq(len(datamono), 1.0 / samplerate)

# ==========================================
# 2. RI-SINTESI CON IRFFT 
# ==========================================
# Ricostruisce il segnale originale usando tutti i coefficienti
syntdata = fft.irfft(datafft, n=len(times))
N=len(times)


# ==========================================
# 3. MASCHERAMENTO DEL RUMORE E RI-SINTESI 
# ==========================================
# Creiamo una copia dei coefficienti per non sovrascrivere l'originale
datafft_cut = datafft.copy()

# ESEMPIO DI MASCHERAMENTO (sostituisci f_rumore con la frequenza letta dal grafico):
# Poniamo a zero i coefficienti attorno al picco del rumore sinusoidale
inf = 20.0  # <-- INSERISCI QUI LA FREQUENZA DEL RUMORE DEL TUO FILE
sup = 400.0  # Finestra in Hz attorno al picco da azzerare
tolleranza=5.0

#maschera = np.abs(fftfreq - f_rumore) < tolleranza
maschera=(fftfreq<inf) | (fftfreq>sup)
#maschera =fftfreq>sup
datafft_cut[maschera] = 0

# Ri-sintetizziamo il segnale filtrato con irfft
syntdata_filtrato = fft.irfft(datafft_cut, n=len(times))

# ==========================================
# 4. RI-SINTESI CON SENI E COSENI 
# ==========================================
# Formula della : x(t) = A_0 + 2 * sum( A_k * cos(2 * pi * f_k * t + phi_k) )
# Nota: dividiamo i moduli di rfft per N per avere le ampiezze fisiche corrette

A = np.abs(datafft_cut) / N
phi = np.angle(datafft_cut)

# Prendiamo solo gli indici delle frequenze non nulle (dove A > soglia) per velocizzare il calcolo
indici_attivi = np.where(A > 1e-4)[0]

# Creiamo un asse dei tempi per il plot (ad es. i primi 0.05s per vedere bene l'onda)
t_plot = times#[times < 0.05]
x_manuale = np.zeros_like(t_plot)

for k in indici_attivi:
  if k == 0:
    x_manuale += A[0]  # Termine continuo A_0 (f = 0 Hz)
  else:
    # fftfreq[k] corrisponde già a k * f_0
    x_manuale += 2 * A[k] * np.cos(2 * np.pi * fftfreq[k] * t_plot + phi[k])

# ==========================================
# 5. CONFRONTO GRAFICO E SALVATAGGIO 
# ==========================================
plt.figure(figsize=(12, 6))
plt.plot(t_plot,datamono[: len(t_plot)],label="Originale (con rumore)",alpha=0.5,color="gray")
plt.plot(t_plot,syntdata_filtrato[: len(t_plot)],label="Filtrato (irfft)",color="blue",linewidth=2)
plt.plot(t_plot,x_manuale,"--",label="Filtrato (somma coseni)",color="red",linewidth=1.5)
plt.title(f"Confronto Ri-sintesi - {name}")
plt.xlabel("Tempo (s)")
plt.ylabel("Ampiezza (u.a.)")
plt.legend(title=f"{inf}<f<{sup}")
plt.xlim(0,0.4)
plt.grid(True)
plt.savefig("sint_masc_2.png")
plt.show()

# Salvataggio su file di testo come mostrato nella
with open("./" + name + "_syntetized.txt", "w") as txt_file:
  for i in range(N):
    txt_file.write(f"{times[i]}\t{syntdata_filtrato[i]}\n")

#===============================================================
name =name[2]
# name = "dati/data2.txt"
# name = "dati/data3.txt"
# for n in name:
samplerate = 44100
with open("dati/data3.txt", "r") as data:
        datax = []
        datay = []
        for line in data:
            p = line.split()
            datax.append(float(p[0]))
            datay.append(float(p[1]))
# Usiamo rfft perché il segnale nel tempo è reale
# Convertiamo in array NumPy per facilitare i calcoli successivi
times = np.array(datax)
datamono = np.array(datay)

print(f"Samplerate: {samplerate} Hz")
print(f"Numero di campioni: {len(times)}")
datafft = fft.rfft(datamono)
#crea le frequenze associate alla sopra
fftfreq = fft.rfftfreq(len(datamono), 1.0 / samplerate)

# ==========================================
# 2. RI-SINTESI CON IRFFT 
# ==========================================
# Ricostruisce il segnale originale usando tutti i coefficienti
syntdata = fft.irfft(datafft, n=len(times))
N=len(times)



# ==========================================
# Creiamo una copia dei coefficienti per non sovrascrivere l'originale
datafft_cut = datafft.copy()

# ESEMPIO DI MASCHERAMENTO (sostituisci f_rumore con la frequenza letta dal grafico):
# Poniamo a zero i coefficienti attorno al picco del rumore sinusoidale
inf = 1200.0  # <-- INSERISCI QUI LA FREQUENZA DEL RUMORE DEL TUO FILE
sup = 4000.0  # Finestra in Hz attorno al picco da azzerare
tolleranza=5.0

#maschera = np.abs(fftfreq - f_rumore) < tolleranza
maschera=(fftfreq<inf) | (fftfreq>sup)
#maschera =fftfreq>sup
datafft_cut[maschera] = 0

# Ri-sintetizziamo il segnale filtrato con irfft
syntdata_filtrato = fft.irfft(datafft_cut, n=len(times))

# ==========================================
# 4. RI-SINTESI CON SENI E COSENI 
# ==========================================
# Formula della  : x(t) = A_0 + 2 * sum( A_k * cos(2 * pi * f_k * t + phi_k) )
# Nota: dividiamo i moduli di rfft per N per avere le ampiezze fisiche corrette

A = np.abs(datafft_cut) / N
phi = np.angle(datafft_cut)

# Prendiamo solo gli indici delle frequenze non nulle (dove A > soglia) per velocizzare il calcolo
indici_attivi = np.where(A > 1e-4)[0]

# Creiamo un asse dei tempi per il plot (ad es. i primi 0.05s per vedere bene l'onda)
t_plot = times#[times < 0.05]
x_manuale = np.zeros_like(t_plot)

for k in indici_attivi:
  if k == 0:
    x_manuale += A[0]  # Termine continuo A_0 (f = 0 Hz)
  else:
    # fftfreq[k] corrisponde già a k * f_0
    x_manuale += 2 * A[k] * np.cos(2 * np.pi * fftfreq[k] * t_plot + phi[k])

# ==========================================
# 5. CONFRONTO GRAFICO E SALVATAGGIO 
# ==========================================
plt.figure(figsize=(12, 6))
plt.plot(t_plot,datamono[: len(t_plot)],label="Originale (con rumore)",alpha=0.5,color="gray")
plt.plot(t_plot,syntdata_filtrato[: len(t_plot)],label="Filtrato (irfft)",color="blue",linewidth=2)
plt.plot(t_plot,x_manuale,"--",label="Filtrato (somma coseni)",color="red",linewidth=1.5)
plt.title(f"Confronto Ri-sintesi - {name}")
plt.xlabel("Tempo (s)")
plt.ylabel("Ampiezza (u.a.)")
plt.legend(title=f"{inf}<f<{sup}")
plt.xlim(0,0.04)
plt.grid(True)
plt.savefig("sint_masc_3.png")
plt.close()

# Salvataggio su file di testo come mostrato nella 
with open("./" + name + "_syntetized.txt", "w") as txt_file:
  for i in range(N):
    txt_file.write(f"{times[i]}\t{syntdata_filtrato[i]}\n")