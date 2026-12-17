#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <signal.h>

static volatile sig_atomic_t handled = 0;
static void handled_signal(int value) { handled = value; }

/* The same two-pointer packed-buffer calling convention as the HIA backend. */
__attribute__((noinline)) void hia_probe_entry(const uint64_t *args, uint64_t *result) {
    const unsigned char *wire = (const unsigned char *)(uintptr_t)args[0];
    volatile unsigned char *state = (volatile unsigned char *)(uintptr_t)args[4];
    unsigned mode = wire[0];
    if (mode == 20) { raise(SIGUSR1); mode = 0; }
    if (mode == 23) { raise(SIGSTOP); mode = 0; }
    if (mode == 21 || mode == 22) mode = 0;
    if (mode == 0) {
        for (unsigned i = 0; i < 8; i++) {
            unsigned char x = state[4088+i];
            state[4088+i] = x;
        }
        uint64_t current;
        memcpy(&current, (const void *)(state+4088), 8);
        __asm__ volatile ("movq %1,(%0)" :: "r"(state+4088), "r"(current) : "memory");
    } else if (mode >= 1 && mode <= 8) {
        unsigned i = mode-1;
        unsigned char x = state[4088+i];
        state[4088+i] = x ^ 1u;
        state[4088+i] = x;
    } else if (mode == 9) {
        uint64_t before, wrong;
        memcpy(&before, (const void *)(state+4084), 8);
        wrong = before ^ (UINT64_C(1)<<32);
        __asm__ volatile ("movq %1,(%0)" :: "r"(state+4084), "r"(wrong) : "memory");
        __asm__ volatile ("movq %1,(%0)" :: "r"(state+4084), "r"(before) : "memory");
    } else if (mode == 10) {
        state[4087] = 1;
        state[4096] = 1;
        (void)state[4088];
    } else if (mode == 11) {
        state[4088] = state[4088] ^ 1u;
    }
    result[0] = 123;
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    unsigned mode = (unsigned)strtoul(argv[1], NULL, 10);
    if (mode == 99) {
        pid_t child = fork();
        if (child < 0) return 3;
        if (child == 0) { execl(argv[0], argv[0], "0", argv[2], (char *)NULL); _exit(4); }
        int status = 0;
        if (waitpid(child, &status, 0) != child || !WIFEXITED(status)) return 5;
        return WEXITSTATUS(status);
    }
    uint64_t family = strtoull(argv[2], NULL, 10);
    if (mode == 20 && signal(SIGUSR1, handled_signal) == SIG_ERR) return 8;
    unsigned char *states[2] = {calloc(1, 8192), calloc(1, 8192)};
    if (!states[0] || !states[1]) return 6;
    for (unsigned f = 0; f < 2; f++) {
        unsigned char wire[32] = {0}, reply[64] = {0}, scratch[64] = {0};
        wire[0] = (unsigned char)mode;
        memcpy(states[f]+4088, &family, 8);
        uint64_t args[8] = {(uint64_t)(uintptr_t)wire, sizeof(wire),
            (uint64_t)(uintptr_t)reply, sizeof(reply), (uint64_t)(uintptr_t)states[f], 8192,
            (uint64_t)(uintptr_t)scratch, sizeof(scratch)};
        uint64_t result[1] = {0};
        hia_probe_entry(args,result);
        if (result[0] != 123) return 7;
    }
    free(states[0]);free(states[1]);
    if (mode == 20 && handled != SIGUSR1) return 9;
    if (mode == 21) return 7;
    if (mode == 22) raise(SIGTERM);
    return 0;
}
