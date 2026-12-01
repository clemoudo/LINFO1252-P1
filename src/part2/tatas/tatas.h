#ifndef TATAS_H
#define TATAS_H

#include "../tas/tas.h"

typedef struct {
    volatile int verrou;
} tatas_t;

static inline void tatas_init(tatas_t *lock) {
    lock->verrou = 0;
}

static inline void tatas_lock(tatas_t *lock) {
    while (xchg(&lock->verrou, 1) == 1) {
        while (lock->verrou == 1) {
        }
    }
}

static inline void tatas_unlock(tatas_t *lock) {
    xchg(&lock->verrou, 0);
}

#endif
