#ifndef RELAY_H
#define RELAY_H

#include <stdint.h>
#include <stdbool.h>

typedef enum {
    RELAY_CH1 = 0,
    RELAY_CH2 = 1,
    RELAY_COUNT
} relay_channel_t;

void relay_init(void);
bool relay_set(relay_channel_t ch, bool on);
bool relay_get(relay_channel_t ch);
void relay_all_off(void);

#endif /* RELAY_H */
