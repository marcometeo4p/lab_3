import os
import matplotlib.pyplot as plt
import numpy as np
from scipy import fft
import soundfile as sf

percorso_file = "parte2/dati/primo.wav"
nome_base = "primo"

# 1. Lettura corretta del file audio .wav
datamono, samplerate = sf.read(percorso_file)

# Se il file fosse stereo (2 colonne), prendiamo solo un canale
if datamono.ndim > 1:
    datamono = datamono[:, 0]

N = len(datamono)
times = np.arange(N) / samplerate

print(f"Samplerate: {samplerate} Hz")
print(f"Numero di campioni: {N}")

# 2. Calcolo FFT e grandezze derivate per il nuovo file
datafft = fft.rfft(datamono)
fftfreq = fft.rfftfreq(N, d=1/samplerate)

# 4. Separazione dei due strumenti (decommenta e imposta f_taglio dopo aver visto il grafico)
f_taglio = 450.0  # <-- MODIFICA QUESTO VALORE osservando il grafico della potenza

# Strumento 1 (frequenze basse < f_taglio)
fft_strum1 = datafft.copy()
fft_strum1[fftfreq >= f_taglio] = 0
audio_strum1 = fft.irfft(fft_strum1, n=N)
sf.write(f"./{nome_base}_strumento1_bassi.wav", audio_strum1, samplerate)

# Strumento 2 (frequenze alte >= f_taglio)
fft_strum2 = datafft.copy()
fft_strum2[fftfreq < f_taglio] = 0
audio_strum2 = fft.irfft(fft_strum2, n=N)
sf.write(f"./{nome_base}_strumento2_acuti.wav", audio_strum2, samplerate)

percorso_file = "parte2/dati/secondo.wav"
nome_base = "secondo"

# 1. Lettura corretta del file audio .wav
datamono, samplerate = sf.read(percorso_file)

# Se il file fosse stereo (2 colonne), prendiamo solo un canale
if datamono.ndim > 1:
    datamono = datamono[:, 0]

N = len(datamono)
times = np.arange(N) / samplerate

print(f"Samplerate: {samplerate} Hz")
print(f"Numero di campioni: {N}")

# 2. Calcolo FFT e grandezze derivate per il nuovo file
datafft = fft.rfft(datamono)
fftfreq = fft.rfftfreq(N, d=1/samplerate)

# 4. Separazione dei due strumenti (decommenta e imposta f_taglio dopo aver visto il grafico)
f_taglio = 450.0  # <-- MODIFICA QUESTO VALORE osservando il grafico della potenza

# Strumento 1 (frequenze basse < f_taglio)
fft_strum1 = datafft.copy()
fft_strum1[fftfreq >= f_taglio] = 0
audio_strum1 = fft.irfft(fft_strum1, n=N)
sf.write(f"./{nome_base}_strumento1_bassi.wav", audio_strum1, samplerate)

# Strumento 2 (frequenze alte >= f_taglio)
fft_strum2 = datafft.copy()
fft_strum2[fftfreq < f_taglio] = 0
audio_strum2 = fft.irfft(fft_strum2, n=N)
sf.write(f"./{nome_base}_strumento2_acuti.wav", audio_strum2, samplerate)