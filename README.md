# LINFO1252 – Projet 1 : Programmation multi-threadée et évaluation de performances

Ce projet s'inscrit dans le cadre du cours **LINFO1252 - Systèmes informatiques** (UCLouvain).  
L'objectif est d'étudier, implémenter et évaluer les performances d'applications concurrentes exploitant les primitives de synchronisation POSIX (mutex et sémaphores), puis les verrous à attente active (test-and-set et test-and-test-and-set).

## Structure du projet

```text
.
├── Makefile                     # Fichier de build principal
├── CMakeLists.txt               # Configuration CMake (IDE / CLion)
├── experiments.sh               # Point d'entrée exécuté sur studsrv via INGInious
├── README.md                    # Documentation du projet
├── Rapport.pdf                  # Rapport d'analyse des résultats (à fournir)
├── data/
│   ├── save_data.sh             # Parse STDOUT et alimente les fichiers CSV
│   ├── *.csv                    # Résultats des benchmarks locaux (non versionnés)
│   └── studsrv_*/               # Traces des mesures sur studsrv (versionnées)
├── graphes/
│   ├── generate_plot.py         # Génération des graphiques (PDF et PNG)
│   └── studsrv_*/               # Graphiques des mesures studsrv (versionnés)
├── src/
│   ├── part1/
│   │   ├── benchmark_part1.sh   # Mesures automatisées de la partie 1
│   │   ├── philosophes.c        # Tâche 1.1
│   │   ├── producer_consumer.c  # Tâche 1.2
│   │   └── reader_writer.c      # Tâche 1.3
│   └── part2/
│       ├── benchmark_compare_lock.sh  # Mesures des verrous (tâches 2.2 et 2.3)
│       ├── compare_lock.c             # Programme de comparaison TAS / TTAS
│       ├── tas/
│       │   ├── benchmark_tas.sh       # Mesures des programmes adaptés (tâche 2.5)
│       │   ├── philosophes_tas.c      # Tâche 2.5
│       │   ├── producer_consumer_tas.c
│       │   ├── reader_writer_tas.c
│       │   ├── sem_tas.h              # Interface sémaphore (tâche 2.4)
│       │   └── tas.h                  # Verrou test-and-set (tâche 2.1)
│       └── tatas/
│           ├── benchmark_tatas.sh     # Mesures des programmes adaptés (tâche 2.5)
│           ├── philosophes_tatas.c    # Tâche 2.5
│           ├── producer_consumer_tatas.c
│           ├── reader_writer_tatas.c
│           ├── sem_tatas.h            # Interface sémaphore (tâche 2.4)
│           └── tatas.h                # Verrou test-and-test-and-set (tâche 2.3)
└── bin/                         # Binaires générés par make (ignoré par Git)
```

Les résultats locaux sont écrits dans `data/` et les graphiques dans `graphes/`. Les dossiers
`data/studsrv_*` et `graphes/studsrv_*` conservent une trace des mesures réalisées sur la machine
dédiée et sont versionnés. Ils ne sont jamais supprimés par `make clean` ni inclus dans `make zip`.

## Partie 1 : primitives de synchronisation POSIX

1. **Dîner des philosophes (`src/part1/philosophes.c`)**
   - Paramètre : nombre de philosophes `N`.
   - Chaque philosophe réalise 1 000 000 de cycles penser/manger.
   - Les phases penser et manger sont immédiates afin de mettre en évidence le coût pur de la synchronisation par mutex.
   - Prévention des interblocages par bris de symétrie sur l'ordre de prise des baguettes.

2. **Producteurs-Consommateurs (`src/part1/producer_consumer.c`)**
   - Paramètres : nombre de producteurs et nombre de consommateurs.
   - Buffer circulaire borné partagé de 8 cases.
   - Production et consommation totales fixes de 131 072 éléments.
   - Synchronisation via un mutex et deux sémaphores de comptage (`vide` et `plein`).
   - Traitement CPU simulé (`for (int i=0; i<10000; i++);`) en dehors de la section critique.

3. **Lecteurs-Écrivains (`src/part1/reader_writer.c`)**
   - Paramètres : nombre d'écrivains et nombre de lecteurs.
   - Priorité stricte aux écrivains (algorithme de Courtois avec `wsem`, `rsem`, `z`, `writecount` et `readcount`).
   - Volumes d'accès : 6 400 écritures et 25 400 lectures au total.
   - Traitement CPU simulé dans la zone critique.

## Partie 2 : synchronisation par attente active

1. **Tâche 2.1 – Verrou test-and-set (`src/part2/tas/tas.h`)**
   - Opération atomique `xchg` implémentée en assembleur inline.
   - Interface `tas_lock()` / `tas_unlock()` (et `tas_init()`).

2. **Tâche 2.2 – Mesure du verrou test-and-set (`src/part2/compare_lock.c`)**
   - Paramètres : type de verrou (`tas` ou `tatas`) et nombre de threads `N`.
   - Chaque thread exécute `32768 / N` sections critiques.
   - Durée de section critique simulée par une boucle de 10 000 itérations.
   - Aucune attente entre deux tentatives d'accès.
   - Mesures pour `N = [1, 2, 4, 8, 16, 32]`, avec 5 répétitions par configuration.

3. **Tâche 2.3 – Verrou test-and-test-and-set (`src/part2/tatas/tatas.h`)**
   - Double boucle : `xchg` puis attente sur une lecture `volatile` avant de retenter.
   - Les résultats TAS et TTAS sont tracés sur un même graphique.

4. **Tâche 2.4 – Interface sémaphore (`src/part2/tas/sem_tas.h`, `src/part2/tatas/sem_tatas.h`)**
   - Interface construite au-dessus des verrous `tas.h` et `tatas.h`.
   - Elle ne repose pas sur les primitives POSIX `sem_wait`, `sem_post`, `sem_init` ou
     `sem_destroy`, ni sur un `pthread_mutex_t`.
   - Les opérations d'attente et de signalisation bloquent ou réveillent les threads à l'aide du
     verrou à attente active fourni.

5. **Tâche 2.5 – Adaptation des trois programmes (`src/part2/tas/`, `src/part2/tatas/`)**
   - Les problèmes des philosophes, des producteurs-consommateurs et des lecteurs-écrivains sont
     réimplémentés avec les sémaphores des tâches 2.4, une version `_tas` et une version `_tatas`.
   - Les interfaces CLI et les volumes d'accès restent identiques à la partie 1.
   - Le traitement CPU des producteurs-consommateurs reste hors section critique, tandis que celui
     des lecteurs-écrivains reste dans la section critique.
   - Les courbes POSIX, TAS et TTAS de chaque problème sont superposées dans les trois graphiques
     de la partie 1.

## Commandes principales (`Makefile`)

### 1. Compilation

Compile tous les programmes en C11 avec `-Wall -Wextra -O0` et `-pthread` :

```bash
make
# ou
make all
```

Exécutables générés dans `bin/` :

- `bin/philosophes`
- `bin/producer_consumer`
- `bin/reader_writer`
- `bin/compare_lock`
- `bin/philosophes_tas`, `bin/producer_consumer_tas`, `bin/reader_writer_tas`
- `bin/philosophes_tatas`, `bin/producer_consumer_tatas`, `bin/reader_writer_tatas`

### 2. Tests

Lance chaque binaire avec une configuration minimale et vérifie les arguments invalides de
`compare_lock`. Les six programmes adaptés sont exécutés sous `timeout 120` afin de détecter un
éventuel interblocage :

```bash
make test
```

### 3. Benchmarks de la partie 1

Compile si nécessaire, exécute les mesures et enregistre les CSV dans `data/` :

```bash
make benchmark
make benchmark TARGET=philosophes
make benchmark TARGET=producer_consumer
make benchmark TARGET=reader_writer
```

### 4. Benchmarks de la partie 2

Mesure les verrous TAS et TTAS, puis les trois programmes adaptés pour chaque verrou, et enregistre
les CSV dans `data/` :

```bash
make benchmark-tas
make benchmark-tatas
make benchmark-part2
```

`make benchmark-tas` et `make benchmark-tatas` acceptent les mêmes sélecteurs que la partie 1 :
`TARGET=philosophes`, `TARGET=producer_consumer` ou `TARGET=reader_writer`.

### 5. Sauvegarde des résultats studsrv

Enregistre les données de retour du serveur dans un dossier horodaté
`data/studsrv_YYYY-MM-DD_HH-MM/` :

```bash
make save-studsrv
make save-studsrv FEEDBACK=mon_feedback.txt
```

### 6. Génération des graphiques

Trace les graphiques conformes aux consignes (axe Y commençant à 0, moyenne avec barres d'erreur
représentant l'écart-type). Chaque graphique de problème superpose les séries POSIX, TAS et TTAS
lorsque les CSV correspondants sont présents ; le graphique `compare_lock` superpose les verrous
TAS et TTAS :

```bash
make plot
make plot DATA=data/studsrv_2026-11-20_11-40
```

Les graphes sont générés aux formats `.pdf` (pour le rapport) et `.png` (300 DPI) dans `graphes/`
(ou dans `graphes/<dossier studsrv>/` pour une source `data/studsrv_*`).

### 7. Nettoyage

Supprime les binaires, `projet1.zip`, les CSV locaux de `data/` et les graphiques locaux de
`graphes/` qui ne sont pas dans un dossier `studsrv_*` :

```bash
make clean
```

Les dossiers `data/studsrv_*` et `graphes/studsrv_*` sont conservés.

### 8. Préparation de l'archive pour INGInious

Génère une archive `projet1.zip` propre et conforme aux exigences d'INGInious. L'archive contient
`Makefile`, `experiments.sh`, `README.md`, `src/`, `graphes/generate_plot.py` et `Rapport.pdf`
s'il existe. Elle exclut `data/`, les graphiques générés, `bin/` et `CMakeLists.txt` :

```bash
make zip
```

## Évaluation des performances

Les configurations mesurées pour chaque programme de la partie 1 correspondent aux nombres de
threads totaux suivants : `[2, 4, 8, 16, 32]`, avec 5 répétitions par configuration.

Pour la partie 2, `compare_lock` est mesuré pour `[1, 2, 4, 8, 16, 32]` threads, tandis que les
trois programmes adaptés TAS et TTAS reprennent les configurations de la partie 1 :
`[2, 4, 8, 16, 32]`. Chaque configuration est répétée 5 fois.

### En local

```bash
make benchmark
make benchmark-part2
```

### Sur la machine dédiée (`studsrv`) via INGInious

1. Générez l'archive avec `make zip`.
2. Soumettez l'archive sur la tâche INGInious correspondante.
3. Copiez le texte de feedback d'INGInious dans le fichier `feedback_studsrv.txt`.
4. Enregistrez les données et tracez les graphiques :

```bash
make save-studsrv
make plot
```
