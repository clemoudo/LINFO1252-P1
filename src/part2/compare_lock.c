#include <errno.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tas/tas.h"
#include "tatas/tatas.h"

#define TOTAL 32768
#define TRAITEMENT 10000

static tas_t verrou_tas;
static tatas_t verrou_tatas;
static int utiliser_tatas = 0;

static void traitement(void) {
    for (int i = 0; i < TRAITEMENT; i++);
}

static void prendre_verrou(void) {
    if (utiliser_tatas) {
        tatas_lock(&verrou_tatas);
    } else {
        tas_lock(&verrou_tas);
    }
}

static void rendre_verrou(void) {
    if (utiliser_tatas) {
        tatas_unlock(&verrou_tatas);
    } else {
        tas_unlock(&verrou_tas);
    }
}

void *travail(void *arg) {
    const int *nb_sections = arg;

    for (int i = 0; i < *nb_sections; i++) {
        prendre_verrou();
        traitement();
        rendre_verrou();
    }

    return NULL;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <tas|tatas> <nb_threads>\n", argv[0]);
        return EXIT_FAILURE;
    }

    if (strcmp(argv[1], "tas") == 0) {
        utiliser_tatas = 0;
    } else if (strcmp(argv[1], "tatas") == 0) {
        utiliser_tatas = 1;
    } else {
        fprintf(stderr, "Erreur: le type de verrou doit être \"tas\" ou \"tatas\".\n");
        return EXIT_FAILURE;
    }

    char *endptr = NULL;
    errno = 0;
    long val = strtol(argv[2], &endptr, 10);
    if (errno != 0 || *endptr != '\0' || endptr == argv[2] || val < 1 || TOTAL % val != 0) {
        fprintf(stderr, "Erreur: le nombre de threads doit être un entier qui divise %d.\n", TOTAL);
        return EXIT_FAILURE;
    }

    const int nb_threads = (int)val;
    const int nb_sections = TOTAL / nb_threads;

    pthread_t threads[nb_threads];
    tas_init(&verrou_tas);
    tatas_init(&verrou_tatas);

    int err;
    for (int i = 0; i < nb_threads; i++) {
        err = pthread_create(&threads[i], NULL, travail, (void *)&nb_sections);
        if (err != 0) {
            fprintf(stderr, "Erreur lors de la création des threads.\n");
            return EXIT_FAILURE;
        }
    }

    for (int i = 0; i < nb_threads; i++) {
        err = pthread_join(threads[i], NULL);
        if (err != 0) {
            fprintf(stderr, "Erreur lors de l'attente des threads.\n");
            return EXIT_FAILURE;
        }
    }

    return EXIT_SUCCESS;
}
