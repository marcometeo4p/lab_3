import os
import matplotlib.pyplot as plt
import numpy as np
from scipy import fft, signal
import soundfile as sf

# ==============================================================================
# CONFIGURAZIONE E PARAMETRI
# ==============================================================================
BASE_DIR = os.path.join("parte2", "dati")
NOMI_FILE = [
    "diapason",
    "pulita_semplice",
    "pulita_media",
    "pulita_difficile",
    "distorta",
    "pulita_pezzo",
    "distorta_pezzo",
    "primo",
    "secondo",
]

SOGLIA_PICCHI = 0.5  # 50% della potenza massima
DISTANZA_PICCHI = 10  # Distanza minima in bin tra picchi
GENERA_GRAFICI = True  # Imposta a True per salvare waveform e spettri FFT
SALVA_COPIA = True  # Imposta a True per salvare la copia originale (Slide 11)


# ==============================================================================
# FUNZIONI DI SUPPORTO
# ==============================================================================

def frequenza_a_nota(f):
  if f <= 0:
    return "N/A"
  note = [
      "Do",
      "Do#",
      "Re",
      "Re#",
      "Mi",
      "Fa",
      "Fa#",
      "Sol",
      "Sol#",
      "La",
      "La#",
      "Si",
  ]
  # Calcola il numero di semitoni di distanza dal La4 (440 Hz, indice MIDI 69)
  n_semitoni = round(12 * np.log2(f / 440.0)) + 69
  nome_nota = note[n_semitoni % 12]
  ottava = (n_semitoni // 12) - 1
  return f"{nome_nota}{ottava}"

def crea_filtri_spettrali(
    num_bin: int, indici_picchi: np.ndarray
) -> dict[str, np.ndarray]:
  """Costruisce le maschere booleane per isolare i picchi spettrali."""
  maschera1 = np.zeros(num_bin, dtype=bool)
  maschera2 = np.zeros(num_bin, dtype=bool)
  maschera3 = np.zeros(num_bin, dtype=bool)
  maschera4 = np.zeros(num_bin, dtype=bool)
  maschera5 = np.zeros(num_bin, dtype=bool)

  if len(indici_picchi) > 0:
    # 1. Solo picco principale
    maschera1[indici_picchi[0]] = True
    # 2. Primi due picchi (lo slicing [:2] evita errori se c'è 1 solo picco)
    maschera2[indici_picchi[:2]] = True
    # 3. Tutti i picchi sopra soglia
    maschera3[indici_picchi] = True
    # 4. Picchi con intorno +-1 bin
    for offset in [-1, 0, 1]:
      maschera4[np.clip(indici_picchi + offset, 0, num_bin - 1)] = True
    # 5. Picchi con intorno +-2 bin
    for offset in [-2, -1, 0, 1, 2]:
      maschera5[np.clip(indici_picchi + offset, 0, num_bin - 1)] = True

  return {
      "picco_principale": maschera1,
      "primi_due_picchi": maschera2,
      "picchi": maschera3,
      "picchi_pm1": maschera4,
      "picchi_pm2": maschera5,
  }


def salva_waveform(
    titolo: str,
    percorso_png: str,
    times: np.ndarray,
    segnale: np.ndarray,
) -> None:
  """Salva il grafico della forma d'onda nel dominio del tempo."""
  fig_wf = plt.figure(figsize=(10, 4))
  plt.plot(times, segnale, color="blue")
  plt.title(titolo)
  plt.xlabel("Tempo (s)")
  plt.ylabel("Ampiezza (u.a.)")
  plt.grid(True)
  plt.tight_layout()
  plt.savefig(percorso_png)
  plt.close(fig_wf)


def salva_grafici_fft(
    nome: str,
    cartella_out: str,
    fftfreq: np.ndarray,
    datafft: np.ndarray,
    potenza: np.ndarray,
    fase: np.ndarray,
) -> None:
  """Salva i 4 pannelli dell'analisi FFT (Potenza, Fase, Reale, Immaginaria)."""
  fig_fft, axs = plt.subplots(2, 2, figsize=(12, 8))
  fig_fft.suptitle(f"Analisi FFT - {nome}")

  axs[0, 0].plot(fftfreq, potenza, color="red")
  axs[0, 0].set_title("Potenza")
  axs[0, 0].set_xlabel("Frequenza (Hz)")

  axs[0, 1].plot(fftfreq, fase, color="green")
  axs[0, 1].set_title("Fase")
  axs[0, 1].set_xlabel("Frequenza (Hz)")

  axs[1, 0].plot(fftfreq, datafft.real, color="blue")
  axs[1, 0].set_title("Parte Reale")
  axs[1, 0].set_xlabel("Frequenza (Hz)")

  axs[1, 1].plot(fftfreq, datafft.imag, color="purple")
  axs[1, 1].set_title("Parte Immaginaria")
  axs[1, 1].set_xlabel("Frequenza (Hz)")

  for ax in axs.flat:
    ax.grid(True)

  plt.tight_layout()
  plt.savefig(os.path.join(cartella_out, f"{nome}-fft.png"))
  plt.close(fig_fft)


def risintesi_coseni(
    dati_puliti: np.ndarray, fftfreq: np.ndarray, times: np.ndarray, N: int
) -> np.ndarray:
  """Ri-sintesi alternativa nel dominio del tempo tramite somma di cosinusoidi (Slide 17)."""
  A = np.abs(dati_puliti) / N
  phi = np.angle(dati_puliti)
  indici_non_nulli = np.where(A > 0)[0]

  syntdata_cos = np.zeros(N)
  for k in indici_non_nulli:
    if k == 0:
      syntdata_cos += A[0]
    else:
      syntdata_cos += 2 * A[k] * np.cos(2 * np.pi * fftfreq[k] * times + phi[k])
  return syntdata_cos


# ==============================================================================
# ESECUZIONE PRINCIPALE
# ==============================================================================
def main() -> None:
  righe_report = []

  for nome in NOMI_FILE:
    filename = os.path.join(BASE_DIR, f"{nome}.wav")
    cartella_output = os.path.join(BASE_DIR, nome)
    os.makedirs(cartella_output, exist_ok=True)

    # 1. Apertura file audio e conversione in mono (Slide 11-13)
    data, samplerate = sf.read(filename)

    if SALVA_COPIA:
      sf.write(
          os.path.join(cartella_output, f"{nome}_copia.wav"), data, samplerate
      )

    datamono = data[:, 0] if data.ndim > 1 else data
    N = len(datamono)
    times = np.arange(N) / samplerate

    intestazione = (
        f"File: {filename} | Samplerate: {samplerate} Hz | Campioni: {N}"
    )
    print(intestazione)
    righe_report.append(f"\n{intestazione}\n{'=' * 62}\n")

    # 2. Calcolo FFT (Slide 14)
    datafft = fft.rfft(datamono)
    fftfreq = fft.rfftfreq(N, 1.0 / samplerate)
    potenza = np.abs(datafft) ** 2
    fase = np.angle(datafft)

    if GENERA_GRAFICI:
      salva_waveform(
          f"Waveform - {nome}",
          os.path.join(cartella_output, f"{nome}-wf.png"),
          times,
          datamono,
      )
      salva_grafici_fft(
          nome,
          cartella_output,
          fftfreq,
          datafft,
          potenza,
          fase,
      )

    # 3. Identificazione dei picchi principali (Slide 15)
    soglia = SOGLIA_PICCHI * np.max(potenza)
    indici_picchi, _ = signal.find_peaks(
        potenza, height=soglia, distance=DISTANZA_PICCHI
    )
    indici_picchi = indici_picchi[np.argsort(potenza[indici_picchi])[::-1]]

    for idx in indici_picchi:
      riga_picco = (
          f"Indice: {idx} | Frequenza: {fftfreq[idx]:.2f} Hz | "
          f"Potenza: {potenza[idx]:.2e}\n"
      )
      righe_report.append(riga_picco)

    # 4. Filtraggio spettrale e ri-sintesi audio (Slide 16-17)
    filtri = crea_filtri_spettrali(len(potenza), indici_picchi)

    for nome_filtro, mask in filtri.items():
      dati_puliti = datafft * mask

      # Ricostruzione tramite FFT inversa (irfft)
      syntdata = fft.irfft(dati_puliti, n=N)
      out_irfft = os.path.join(cartella_output, f"f_{nome_filtro}.wav")
      sf.write(out_irfft, syntdata, samplerate)

      # Grafico waveform del file filtrato con irfft
      if GENERA_GRAFICI:
        salva_waveform(
            f"Waveform Filtrata ({nome_filtro}) - {nome}",
            os.path.join(cartella_output, f"f_{nome_filtro}-wf.png"),
            times,
            syntdata,
        )

      # Ricostruzione tramite somma di coseni
      syntdata_cos = risintesi_coseni(dati_puliti, fftfreq, times, N)
      out_cos = os.path.join(cartella_output, f"f_{nome_filtro}_cos.wav")
      sf.write(out_cos, syntdata_cos, samplerate)

  # 5. Salvataggio report finale
  with open("report.txt", "w", encoding="utf-8") as txt_file:
    txt_file.writelines(righe_report)


if __name__ == "__main__":
  main()