/* The first program after every start of the chip (D-89). It starts the newest of the two programs that can be trusted. With the adapter in the
 * battery's place it takes an update instead. It is never replaced by an update itself, so it knows as little as possible of all the rest. */
#ifndef LOADER_H
#define LOADER_H

void loader(void) __attribute__((noreturn));

#endif
