/* Original teaching fixture. AT&T syntax. Linux x86-64 capture harness. */
.text
.global trace_run
.global caller_push, caller_frame, caller_arg, caller_call
.global caller_resume, caller_ret
.global callee_push, callee_frame, callee_add, callee_pop, callee_ret
.global runner_return

trace_run:
    /* Harness only: set up a dedicated sample stack and enable single-stepping. */
    movq %rsp, saved_rsp(%rip)
    movq %rbp, saved_rbp(%rip)
    leaq trace_stack_top(%rip), %rsp
    xorl %ebp, %ebp
    xorl %edi, %edi
    xorl %eax, %eax
    pushfq
    orq $0x100, (%rsp)
    popfq
    call caller_push
runner_return:
    /* The capture has stopped before this instruction. */
    movq saved_rbp(%rip), %rbp
    movq saved_rsp(%rip), %rsp
    retq

/* caller */
caller_push:
    pushq %rbp
caller_frame:
    movq %rsp, %rbp
caller_arg:
    movl $41, %edi
caller_call:
    call callee_push
caller_resume:
    popq %rbp
caller_ret:
    retq

/* add_one */
callee_push:
    pushq %rbp
callee_frame:
    movq %rsp, %rbp
callee_add:
    leal 1(%rdi), %eax
callee_pop:
    popq %rbp
callee_ret:
    retq

.data
.p2align 4
    .fill 256, 1, 0xcc
.global trace_stack_top
trace_stack_top:

.bss
.p2align 3
saved_rsp: .zero 8
saved_rbp: .zero 8

.section .note.GNU-stack,"",@progbits
