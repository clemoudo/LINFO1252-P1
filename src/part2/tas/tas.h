#ifndef TAS_H
#define TAS_H

typedef struct {
    int verrou;
} tas_t;

static inline int xchg(volatile int *adresse, int valeur) {
    __asm__ volatile ("xchg %0, %1"
                      : "+r" (valeur), "+m" (*adresse)
                      :
                      : "memory");
    return valeur;
}

static inline void tas_init(tas_t *lock) {
    lock->verrou = 0;
}

static inline void tas_lock(tas_t *lock) {
    while (xchg(&lock->verrou, 1) == 1) {
    }
}

static inline void tas_unlock(tas_t *lock) {
    xchg(&lock->verrou, 0);
}

#endif
