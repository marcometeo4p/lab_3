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
soglia_l1=[-0.07,-0.035,-0.035,-0.033,-0.08,-0.08,-0.08,-0.08]
soglia_l2=[-0.08,-0.08,-0.075,-0.06,-0.04,-0.04,0.075]
soglia_l3=[0.065,0.055,0.065,0.065,0.06,0.06,0.06,0.06,0.06]

file_l2_completi = sorted((base_dir / 'l2').rglob('*.csv'))
file_l2 = file_l2_completi[:4] + [file_l2_completi[i] for i in (5, 6, 8)]
file_l3 = sorted(
    (base_dir / 'l3').rglob('*.csv'),
    key=lambda file: int(file.stem.replace('NewFile', ''))
)[:len(soglia_l3)]

gruppi = [
    ('l1', file_l1, arr_l[0], soglia_l1, 'tab:blue'),
    ('l2', file_l2, arr_l[1], soglia_l2, 'tab:orange'),
    ('l3', file_l3, arr_l[2], soglia_l3, 'tab:green'),
]

risultati_g = []
medie_g = {}

for nome_gruppo, files, lunghezza, soglie, colore in gruppi:
    if len(files) != len(soglie):
        raise ValueError(
            f"Il gruppo {nome_gruppo} ha {len(files)} file ma "
            f"{len(soglie)} soglie."
        )

    print(f"\n--- Misure {nome_gruppo}: L = {lunghezza:.3f} ± {sigma_l:.3f} m ---")
    risultati_gruppo = []
    for file, soglia in zip(files, soglie):
        misura = funzioni.misura_g_pendolante(
            file,
            lunghezza=lunghezza,
            sigma_l=sigma_l,
            soglia=soglia,
        )
        misura_riga = {
            'gruppo': nome_gruppo,
            'file': file,
            'lunghezza': lunghezza,
            'sigma_l': sigma_l,
            'soglia': soglia,
            **misura,
        }
        misura_riga['g_err_stat'] = (
            2 * misura['g'] * misura['T_err'] / misura['T_medio']
        )
        misura_riga['g_err_lunghezza'] = misura['g'] * sigma_l / lunghezza
        risultati_g.append(misura_riga)
        risultati_gruppo.append(misura_riga)
        print(
            f"{file.name}: g = {misura['g']:.4f} ± "
            f"{misura['g_err']:.4f} m/s²"
        )

    risultati_validi = [
        riga for riga in risultati_gruppo
        if np.isfinite(riga['g']) and np.isfinite(riga['g_err_stat'])
        and riga['g_err_stat'] > 0
    ]
    for riga in risultati_gruppo:
        if riga not in risultati_validi:
            print(
                f"Esclusa dalla media pesata: {riga['file'].name}, "
                "numero di periodi insufficiente per stimare l'incertezza."
            )
    if not risultati_validi:
        raise ValueError(f"Nessuna misura valida nel gruppo {nome_gruppo}.")

    pesi = np.array([1 / riga['g_err_stat']**2 for riga in risultati_validi])
    valori_g = np.array([riga['g'] for riga in risultati_validi])
    media = np.average(valori_g, weights=pesi)
    sigma_stat = np.sqrt(1 / pesi.sum())
    sigma_lunghezza = media * sigma_l / lunghezza
    sigma_tot = np.hypot(sigma_stat, sigma_lunghezza)
    chi_quadro = np.sum(pesi * (valori_g - media)**2)

    medie_g[nome_gruppo] = {
        'lunghezza': lunghezza,
        'g': media,
        'g_err_stat': sigma_stat,
        'g_err_lunghezza': sigma_lunghezza,
        'g_err': sigma_tot,
        'chi_quadro_ridotto': (
            chi_quadro / (len(risultati_gruppo) - 1)
            if len(risultati_validi) > 1 else float('nan')
        ),
        'colore': colore,
    }
    print(
        f"Media pesata {nome_gruppo}: g = {media:.4f} ± "
        f"{sigma_tot:.4f} m/s² "
        f"(stat. {sigma_stat:.4f}, lunghezza {sigma_lunghezza:.4f}; "
        f"chi² ridotto = {medie_g[nome_gruppo]['chi_quadro_ridotto']:.2f})"
    )

pesi_gruppi = np.array([1 / gruppo['g_err']**2 for gruppo in medie_g.values()])
valori_gruppi = np.array([gruppo['g'] for gruppo in medie_g.values()])
media_pesata_g = np.average(valori_gruppi, weights=pesi_gruppi)
sigma_formale_media_pesata_g = np.sqrt(1 / pesi_gruppi.sum())
chi_quadro_tot = np.sum(
    pesi_gruppi * (valori_gruppi - media_pesata_g)**2
)
chi_quadro_ridotto_tot = chi_quadro_tot / (len(medie_g) - 1)
fattore_birge = max(1.0, np.sqrt(chi_quadro_ridotto_tot))
sigma_media_pesata_g = sigma_formale_media_pesata_g * fattore_birge
print(
    f"\nMedia pesata complessiva (sulle tre lunghezze): "
    f"g = {media_pesata_g:.4f} ± {sigma_formale_media_pesata_g:.4f} m/s² "
    f"(errore formale, chi² ridotto = {chi_quadro_ridotto_tot:.2f})."
)
if fattore_birge > 1:
    print(
        f"Dispersione superiore a quella attesa: errore aumentato con il "
        f"fattore di Birge ({fattore_birge:.2f}), "
        f"g = {media_pesata_g:.4f} ± {sigma_media_pesata_g:.4f} m/s²."
    )

fig, ax = plt.subplots(figsize=(9, 6))
for indice_gruppo, (nome_gruppo, files, lunghezza, soglie, colore) in enumerate(gruppi):
    misure = [
        riga for riga in risultati_g
        if riga['gruppo'] == nome_gruppo
        and np.isfinite(riga['g']) and np.isfinite(riga['g_err'])
    ]
    ascisse = indice_gruppo + np.linspace(-0.15, 0.15, len(misure))
    ax.errorbar(
        ascisse,
        [riga['g'] for riga in misure],
        yerr=[riga['g_err'] for riga in misure],
        fmt='o',
        color=colore,
        capsize=3,
        label=f'{nome_gruppo} (L = {lunghezza:.3f} m)',
    )
    ax.errorbar(
        indice_gruppo,
        medie_g[nome_gruppo]['g'],
        yerr=medie_g[nome_gruppo]['g_err'],
        fmt='D',
        color=colore,
        markeredgecolor='black',
        capsize=5,
        markersize=7,
    )

ax.axhline(
    media_pesata_g,
    color='black',
    linestyle='--',
    label=f'Media pesata = {media_pesata_g:.3f} ± {sigma_media_pesata_g:.3f} m/s²',
)
ax.set_xticks(range(len(gruppi)), [gruppo[0] for gruppo in gruppi])
ax.set_xlabel('Gruppo di misure')
ax.set_ylabel('Accelerazione di gravità g (m/s²)')
ax.set_title('Stima di g con pendolo')
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()
percorso_grafico = base_dir / 'g_pendolo.png'
fig.savefig(percorso_grafico, dpi=200)
plt.close(fig)
print(f"Grafico salvato in: {percorso_grafico}")