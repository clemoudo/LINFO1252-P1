#!/usr/bin/env python3
"""
Script de post-traitement et de représentation graphique des performances (LINFO1252).
Génère les graphiques d'évaluation des performances pour :
  - Le problème des philosophes
  - Le problème des producteurs-consommateurs
  - Le problème des lecteurs-écrivains
  - Les verrous à attente active de la partie 2 (tâches 2.2 et 2.3)

Utilisation :
  python3 graphes/generate_plot.py                                      # Lit dans 'data/' et écrit dans 'graphes/'
  python3 graphes/generate_plot.py data/studsrv_2026-11-20_11-40        # Lit dans le dossier spécifié
  python3 graphes/generate_plot.py data/mon_dossier graphes/mes_plots   # Dossier d'entrée et dossier de sortie
  python3 graphes/generate_plot.py data/philosophes.csv                 # Pour un fichier CSV individuel
"""

import os
import sys
import csv
import numpy as np
import matplotlib.pyplot as plt

# Configuration des métadonnées pour chaque programme
BENCHMARKS = {
    "philosophes": {
        "title": "Problème des philosophes (1 000 000 cycles)",
        "xlabel": "Nombre de philosophes (threads)",
        "output_prefix": "philosophes",
        "series": [
            {"label": "POSIX", "filename": "philosophes.csv", "color": "#1f77b4"},       # Bleu
            {"label": "TAS", "filename": "philosophes_tas.csv", "color": "#ff7f0e"},      # Orange
            {"label": "TTAS", "filename": "philosophes_tatas.csv", "color": "#2ca02c"},   # Vert
        ],
    },
    "producer_consumer": {
        "title": "Problème des producteurs-consommateurs (131 072 éléments)",
        "xlabel": "Nombre total de threads (N/2 producteurs, N/2 consommateurs)",
        "output_prefix": "producer_consumer",
        "series": [
            {"label": "POSIX", "filename": "producer_consumer.csv", "color": "#1f77b4"},
            {"label": "TAS", "filename": "producer_consumer_tas.csv", "color": "#ff7f0e"},
            {"label": "TTAS", "filename": "producer_consumer_tatas.csv", "color": "#2ca02c"},
        ],
    },
    "reader_writer": {
        "title": "Problème des lecteurs-écrivains (6 400 écritures, 25 400 lectures)",
        "xlabel": "Nombre total de threads (N/2 écrivains, N/2 lecteurs)",
        "output_prefix": "reader_writer",
        "series": [
            {"label": "POSIX", "filename": "reader_writer.csv", "color": "#1f77b4"},
            {"label": "TAS", "filename": "reader_writer_tas.csv", "color": "#ff7f0e"},
            {"label": "TTAS", "filename": "reader_writer_tatas.csv", "color": "#2ca02c"},
        ],
    },
}


def load_csv(csv_path):
    """Lit un fichier CSV de mesures et retourne (threads, means, stds, all_runs)."""
    threads = []
    means = []
    stds = []
    all_runs = []

    if not os.path.isfile(csv_path):
        return None

    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)

        for row in reader:
            if not row or not row[0].strip():
                continue
            nb_threads = int(row[0].strip())
            runs = [float(val.strip()) for val in row[1:] if val.strip()]

            if not runs:
                continue

            mean_time = np.mean(runs)
            std_time = np.std(runs, ddof=1) if len(runs) > 1 else 0.0

            threads.append(nb_threads)
            means.append(mean_time)
            stds.append(std_time)
            all_runs.append(runs)

    return threads, means, stds, all_runs


def plot_benchmark(key, config, data_dir, output_dir="graphes", series=None):
    """Génère et sauvegarde le graphique multi-séries pour un benchmark donné."""
    if series is None:
        series = config["series"]

    fig, ax = plt.subplots(figsize=(8, 5.5))
    max_y = 0.0
    tous_threads = set()
    plotted = 0

    for serie in series:
        csv_path = serie.get("path") or os.path.join(data_dir, serie["filename"])
        data = load_csv(csv_path)

        if data is None:
            print(f"Fichier introuvable : '{csv_path}' (ignorer)", file=sys.stderr)
            continue

        threads, means, stds, _ = data
        if not threads:
            print(f"Aucune donnée valide dans '{csv_path}'.", file=sys.stderr)
            continue

        print(f"\nRésultats pour '{key}' - {serie['label']} ({csv_path}) :")
        for t, m, s in zip(threads, means, stds):
            print(f"   - {t:2d} threads : moyenne = {m:.3f} s  |  écart-type = {s:.3f} s")

        color = serie["color"]
        # Tracé avec moyenne et barres d'erreur représentant l'écart-type
        ax.errorbar(
            threads,
            means,
            yerr=stds,
            fmt='-o',
            color=color,
            ecolor=color,
            elinewidth=1.6,
            capsize=5,
            capthick=1.5,
            linewidth=1.8,
            markersize=6,
            label=f"{serie['label']} (moyenne ± écart-type, 5 mesures)"
        )

        max_y = max(max_y, max(m + s for m, s in zip(means, stds)))
        tous_threads.update(threads)
        plotted += 1

    if not plotted:
        plt.close(fig)
        return False

    # Contrainte de l'énoncé : L'axe des y doit systématiquement commencer à 0
    ax.set_ylim(bottom=0, top=max_y * 1.15)

    # Graduation explicite sur les puissances de 2 mesurées
    ax.set_xticks(sorted(tous_threads))
    ax.set_xlim(left=0, right=max(tous_threads) + 2)

    # Titres clairs et explicites
    ax.set_xlabel(config["xlabel"], fontsize=11, fontweight="bold", labelpad=8)
    ax.set_ylabel("Temps d'exécution [secondes]", fontsize=11, fontweight="bold", labelpad=8)
    ax.set_title(config["title"], fontsize=12, fontweight="bold", pad=12)

    # Grille et légende
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="best", fontsize=10, framealpha=0.9)

    plt.tight_layout()

    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, f"{config['output_prefix']}.pdf")
    png_path = os.path.join(output_dir, f"{config['output_prefix']}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)

    print(f"   => Graphiques générés : {pdf_path} et {png_path}")
    return True


def plot_compare_lock(data_dir, output_dir="graphes"):
    """Trace sur une même figure les deux verrous à attente active (tâches 2.2 et 2.3)."""
    courbes = [
        ("Test-and-set", "compare_lock_tas.csv", "#ff7f0e"),
        ("Test-and-test-and-set", "compare_lock_tatas.csv", "#1f77b4"),
    ]

    fig, ax = plt.subplots(figsize=(8, 5.5))
    max_y = 0.0
    tous_threads = set()

    for label, filename, color in courbes:
        csv_path = os.path.join(data_dir, filename)
        data = load_csv(csv_path)

        if data is None:
            print(f"Fichier introuvable : '{csv_path}' (ignorer)", file=sys.stderr)
            continue

        threads, means, stds, _ = data
        if not threads:
            continue

        print(f"\nRésultats pour '{label}' ({csv_path}) :")
        for t, m, s in zip(threads, means, stds):
            print(f"   - {t:2d} threads : moyenne = {m:.3f} s  |  écart-type = {s:.3f} s")

        ax.errorbar(
            threads,
            means,
            yerr=stds,
            fmt='-o',
            color=color,
            ecolor=color,
            elinewidth=1.6,
            capsize=5,
            capthick=1.5,
            linewidth=1.8,
            markersize=6,
            label=f"{label} (moyenne ± écart-type, 5 mesures)"
        )
        max_y = max(max_y, max(m + s for m, s in zip(means, stds)))
        tous_threads.update(threads)

    if not tous_threads:
        plt.close(fig)
        return False

    # Contrainte de l'énoncé : L'axe des y doit systématiquement commencer à 0
    ax.set_ylim(bottom=0, top=max_y * 1.15)
    ax.set_xticks(sorted(tous_threads))
    ax.set_xlim(left=0, right=max(tous_threads) + 2)

    ax.set_xlabel("Nombre de threads", fontsize=11, fontweight="bold", labelpad=8)
    ax.set_ylabel("Temps d'exécution [secondes]", fontsize=11, fontweight="bold", labelpad=8)
    ax.set_title("Verrous à attente active (32 768 sections critiques)", fontsize=12, fontweight="bold", pad=12)

    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper left", fontsize=10, framealpha=0.9)

    plt.tight_layout()

    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "compare_lock.pdf")
    png_path = os.path.join(output_dir, "compare_lock.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)

    print(f"   => Graphiques générés : {pdf_path} et {png_path}")
    return True


def resolve_data_path(path):
    """Résout le chemin vers data/ que le script soit lancé depuis la racine ou depuis graphes/."""
    if os.path.exists(path):
        return path
    alt = os.path.join("..", path)
    if os.path.exists(alt):
        return alt
    return path


def main():
    arg1 = sys.argv[1] if len(sys.argv) > 1 else resolve_data_path("data")
    arg2 = sys.argv[2] if len(sys.argv) > 2 else None

    # CAS 1 : L'argument est un fichier CSV individuel
    if os.path.isfile(arg1) or arg1.endswith(".csv"):
        target_csv = arg1
        name = os.path.splitext(os.path.basename(target_csv))[0]
        output_dir = arg2 if arg2 else "graphes"

        if name.endswith("_tatas"):
            label, color = "TTAS", "#2ca02c"
        elif name.endswith("_tas"):
            label, color = "TAS", "#ff7f0e"
        else:
            label, color = "POSIX", "#1f77b4"

        config = BENCHMARKS.get(name, {
            "title": f"Évaluation des performances - {name}",
            "xlabel": "Nombre total de threads",
            "output_prefix": name,
        })
        series = [{"label": label, "path": target_csv, "color": color}]
        plot_benchmark(
            name,
            config,
            os.path.dirname(target_csv) or ".",
            output_dir=output_dir,
            series=series,
        )
        return

    # CAS 2 : L'argument est un dossier
    data_dir = resolve_data_path(arg1)

    # Détermination du dossier de sortie des graphiques
    if arg2:
        output_dir = arg2
    else:
        folder_name = os.path.basename(data_dir.rstrip("/\\"))
        if folder_name and folder_name != "data":
            output_dir = os.path.join("graphes", folder_name)
        else:
            output_dir = "graphes"

    print("======================================================")
    print(" Génération des graphiques de performance (LINFO1252)")
    print(f" Dossier source CSV : '{data_dir}'")
    print(f" Dossier de sortie   : '{output_dir}'")
    print("======================================================")

    generated = 0
    for key, config in BENCHMARKS.items():
        if plot_benchmark(key, config, data_dir, output_dir=output_dir):
            generated += 1

    # Partie 2 : les deux verrous à attente active sur une même figure
    if plot_compare_lock(data_dir, output_dir):
        generated += 1

    print("\n======================================================")
    print(f" {generated} / {len(BENCHMARKS) + 1} graphiques générés dans le dossier '{output_dir}/'.")
    print("======================================================")


if __name__ == "__main__":
    main()
