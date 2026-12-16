/* Native, bounded instruction capture of original teaching fixtures only. */
#define _GNU_SOURCE
#include <inttypes.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include <unistd.h>

typedef uint32_t (*fixture)(uint32_t, uint32_t);
extern uint32_t cf_run(uint32_t, uint32_t, fixture);
extern uint32_t cf_signed(uint32_t, uint32_t), cf_unsigned(uint32_t, uint32_t), cf_loop(uint32_t, uint32_t);
extern int signed_less(int32_t, int32_t), unsigned_less(uint32_t, uint32_t);
extern uint32_t count_up(uint32_t);

#define LABELS(X) X(s_branch) X(s_false) X(s_ret_f) X(s_true) X(s_ret_t) \
    X(u_branch) X(u_false) X(u_ret_f) X(u_true) X(u_ret_t) \
    X(l_test) X(l_branch) X(l_body) X(l_repeat) X(l_exit) X(cf_finished)
#define DECL(x) extern unsigned char x[];
LABELS(DECL)
#undef DECL
#define ITEM(x) {(uintptr_t)x, #x},
static const struct { uintptr_t address; const char *name; } known[] = {
    {(uintptr_t)cf_signed,"cf_signed"}, {(uintptr_t)cf_unsigned,"cf_unsigned"},
    {(uintptr_t)cf_loop,"cf_loop"}, LABELS(ITEM)
};
#undef ITEM

enum { CAPACITY = 128 };
static unsigned char alt[65536] __attribute__((aligned(16)));
static volatile sig_atomic_t frames;
static struct { uintptr_t pc; uint32_t eax, edi, esi, flags; } snapshots[CAPACITY];

static void capture(int signo, siginfo_t *info, void *context) {
    int i = frames;
    if (signo != SIGTRAP || info->si_code != TRAP_TRACE || i >= CAPACITY) _exit(91);
    greg_t *r = ((ucontext_t *)context)->uc_mcontext.gregs;
    snapshots[i].pc = (uintptr_t)r[REG_RIP];
    snapshots[i].eax = (uint32_t)r[REG_RAX];
    snapshots[i].edi = (uint32_t)r[REG_RDI];
    snapshots[i].esi = (uint32_t)r[REG_RSI];
    snapshots[i].flags = (uint32_t)r[REG_EFL] & 0x8c1u; /* OF, SF, ZF, CF */
    if (snapshots[i].pc == (uintptr_t)cf_finished) r[REG_EFL] &= ~(greg_t)0x100;
    frames = i + 1;
}

static const char *name(uintptr_t pc) {
    for (unsigned i = 0; i < sizeof(known)/sizeof(known[0]); ++i) {
        if (known[i].address == pc) return known[i].name;
    }
    return "?";
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    uint32_t a = (uint32_t)strtoull(argv[2],0,10), b = (uint32_t)strtoull(argv[3],0,10);
    const char which = argv[1][0];
    fixture f;
    uint32_t expected;
    if (which == 's') {
        int32_t sa, sb;
        memcpy(&sa,&a,sizeof sa);
        memcpy(&sb,&b,sizeof sb);
        f = cf_signed;
        expected = (uint32_t)signed_less(sa,sb);
    } else if (which == 'u') {
        f = cf_unsigned;
        expected = (uint32_t)unsigned_less(a,b);
    } else if (which == 'l' && a <= 20) {
        f = cf_loop;
        expected = count_up(a);
    } else return 2;
    stack_t stack = {.ss_sp=alt,.ss_size=sizeof alt,.ss_flags=0};
    struct sigaction action = {.sa_sigaction=capture,.sa_flags=SA_SIGINFO|SA_ONSTACK};
    if (sigaltstack(&stack,0) || sigemptyset(&action.sa_mask) || sigaction(SIGTRAP,&action,0)) return 3;
    if (cf_run(a,b,f) != expected || !frames || snapshots[frames-1].pc != (uintptr_t)cf_finished)
        return 4;
    printf("[");
    for (int i = 0; i < frames; i++) {
        if (i) printf(",");
        printf("[\"%s\",%" PRIu32 ",%" PRIu32 ",%" PRIu32 ",%" PRIu32 "]",name(snapshots[i].pc),
            snapshots[i].eax,snapshots[i].edi,snapshots[i].esi,snapshots[i].flags);
    }
    puts("]");
    return 0;
}
