#ifndef SEM_TAS_H
#define SEM_TAS_H
#include <stdbool.h>
#include <stdlib.h>
#include <sched.h>
#include "tas.h"

typedef struct {
    int count;      // semaphore value
    tas_t lock;     // protects count
} sem_tas_t;

static inline int sem_tas_init(sem_tas_t *s, int value) {
    if (value < 0) return EXIT_FAILURE;
    tas_init(&s->lock);
    s->count = value;
    return EXIT_SUCCESS;
}

static inline int sem_tas_wait(sem_tas_t *s) {
    while (true) {
        tas_lock(&s->lock);
        if (s->count > 0) {
            s->count--;
            tas_unlock(&s->lock);
            return EXIT_SUCCESS;
        }
        tas_unlock(&s->lock);
        sched_yield();
    }
}

static inline int sem_tas_post(sem_tas_t *s) {
    tas_lock(&s->lock);
    s->count++;
    tas_unlock(&s->lock);
    return EXIT_SUCCESS;
}

static inline int sem_tas_destroy(sem_tas_t *s) {
    s->count = 0;
    return EXIT_SUCCESS;
}

#endif
