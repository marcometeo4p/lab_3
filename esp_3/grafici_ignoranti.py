from pathlib import Path
import funzioni
# --- ESECUZIONE SU TUTTE LE SOTTOCARTELLE ---

# Inserisci qui il percorso della cartella principale ('.' significa la cartella corrente)
cartella_principale = Path('.')

# rglob('*.csv') cerca ricorsivamente tutti i file .csv in tutte le sottocartelle
file_trovati = list(cartella_principale.rglob('*.csv'))

print(f"Trovati {len(file_trovati)} file CSV. Inizio elaborazione...")

for file_csv in file_trovati:
    try:
        funzioni.graf(file_csv)
        print(f"Creato: {file_csv.with_suffix('.png')}")
    except Exception as e:
        print(f"Errore sul file {file_csv}: {e}")

print("Elaborazione completata!")