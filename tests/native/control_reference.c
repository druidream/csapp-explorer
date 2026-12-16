#include <stdint.h>

int signed_less(int32_t a, int32_t b) {
    return a < b;
}

int unsigned_less(uint32_t a, uint32_t b) {
    return a < b;
}

uint32_t count_up(uint32_t limit) {
    uint32_t i = 0;
    while (i < limit) {
        ++i;
    }
    return i;
}
