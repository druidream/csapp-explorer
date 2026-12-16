// Capture actual CPU states between instructions of the fixed teaching fixture.
#define _GNU_SOURCE
#include <inttypes.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <ucontext.h>
#include <unistd.h>

extern int trace_run(void);
extern unsigned char trace_stack_top[];
extern unsigned char caller_push[], caller_frame[], caller_arg[], caller_call[];
extern unsigned char callee_push[], callee_frame[], callee_add[], callee_pop[], callee_ret[];
extern unsigned char caller_resume[], caller_ret[], runner_return[];

static const struct { const unsigned char *pc; const char *name; } known[] = {
    {caller_push, "caller_push"}, {caller_frame, "caller_frame"},
    {caller_arg, "caller_arg"}, {caller_call, "caller_call"},
    {callee_push, "callee_push"}, {callee_frame, "callee_frame"},
    {callee_add, "callee_add"}, {callee_pop, "callee_pop"}, {callee_ret, "callee_ret"},
    {caller_resume, "caller_resume"}, {caller_ret, "caller_ret"}, {runner_return, "runner_return"},
};

enum { CAPACITY = 32 };
static unsigned char alternate_stack[65536] __attribute__((aligned(16)));
static volatile sig_atomic_t count;
static struct frame {
    uintptr_t pc, rsp, rbp, rdi, rax;
    uint64_t slot[4];
} records[CAPACITY];

static void snapshot(int signal, siginfo_t *info, void *context) {
    const int i = count;
    if (signal != SIGTRAP || info->si_code != TRAP_TRACE || i >= CAPACITY) _exit(91);
    greg_t *r = ((ucontext_t *)context)->uc_mcontext.gregs;
    const uintptr_t pc = (uintptr_t)r[REG_RIP];
    if (pc == (uintptr_t)runner_return) r[REG_EFL] &= ~(greg_t)0x100;
    struct frame *f = &records[i];
    f->pc = pc;
    f->rsp = (uintptr_t)r[REG_RSP];
    f->rbp = (uintptr_t)r[REG_RBP];
    f->rdi = (uintptr_t)r[REG_RDI];
    f->rax = (uintptr_t)r[REG_RAX];
    const uintptr_t origin = (uintptr_t)trace_stack_top - 8;
    for (unsigned j = 0; j < 4; ++j) {
        f->slot[j] = *(const volatile uint64_t *)(origin - j * 8);
    }
    count = i + 1;
}

static const char *pc_name(uintptr_t addr) {
    for (unsigned i = 0; i < sizeof(known) / sizeof(known[0]); ++i) {
        if (addr == (uintptr_t)known[i].pc) return known[i].name;
    }
    return "unexpected";
}

static void word(uint64_t value, intptr_t origin) {
    if (value == 0xccccccccccccccccULL) printf("\"unused\"");
    else if (value == (uintptr_t)runner_return) printf("\"runner_return\"");
    else if (value == (uintptr_t)caller_resume) printf("\"caller_resume\"");
    else if (value == 0) printf("\"zero\"");
    else if (value >= (uintptr_t)(origin - 24) && value <= (uintptr_t)origin)
        printf("\"frame:%" PRIdPTR "\"", (intptr_t)value - origin);
    else printf("\"unexpected:%" PRIx64 "\"", value);
}

int main(void) {
    stack_t stack = { .ss_sp = alternate_stack, .ss_size = sizeof(alternate_stack), .ss_flags = 0 };
    if (sigaltstack(&stack, 0) != 0) return 1;
    struct sigaction action = { .sa_sigaction = snapshot, .sa_flags = SA_SIGINFO | SA_ONSTACK };
    if (sigemptyset(&action.sa_mask) != 0 || sigaction(SIGTRAP, &action, 0) != 0) return 2;
    if (trace_run() != 42 || count != 12) return 3;
    const intptr_t origin = (intptr_t)trace_stack_top - 8;
    puts("[");
    for (int i = 0; i < count; ++i) {
        const struct frame *f = &records[i];
        printf("{\"pc\":\"%s\",\"rsp\":%" PRIdPTR ",\"rbp\":", pc_name(f->pc), (intptr_t)f->rsp - origin);
        if (f->rbp) printf("%" PRIdPTR, (intptr_t)f->rbp - origin); else printf("null");
        printf(",\"rdi\":%" PRIuPTR ",\"rax\":%" PRIuPTR ",\"slots\":[", f->rdi, f->rax);
        for (unsigned j = 0; j < 4; ++j) { if (j) putchar(','); word(f->slot[j], origin); }
        printf("]}%s\n", i + 1 < count ? "," : "");
    }
    puts("]");
    return 0;
}
