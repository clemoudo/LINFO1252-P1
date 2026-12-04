#ifndef SEM_TATAS_H
#define SEM_TATAS_H
#include <stdbool.h>
#include <stdlib.h>
#include <sched.h>
#include "tatas.h"

typedef struct {
    int count;        // semaphore value
    tatas_t lock;     // protects count
} sem_tatas_t;

static inline int sem_tatas_init(sem_tatas_t *s, int value) {
    if (value < 0) return EXIT_FAILURE;
    tatas_init(&s->lock);
    s->count = value;
    return EXIT_SUCCESS;
}

static inline int sem_tatas_wait(sem_tatas_t *s) {
    while (true) {
        tatas_lock(&s->lock);
        if (s->count > 0) {
            s->count--;
            tatas_unlock(&s->lock);
            return EXIT_SUCCESS;
        }
        tatas_unlock(&s->lock);
        sched_yield();
    }
}

static inline int sem_tatas_post(sem_tatas_t *s) {
    tatas_lock(&s->lock);
    s->count++;
    tatas_unlock(&s->lock);
    return EXIT_SUCCESS;
}

static inline int sem_tatas_destroy(sem_tatas_t *s) {
    s->count = 0;
    return EXIT_SUCCESS;
}

#endif
