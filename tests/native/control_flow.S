/* Original System V AMD64 implementations of the three C reference functions. */
.text

.global cf_run, cf_finished
.type cf_run, @function
cf_run:
    subq $8, %rsp
    xorl %eax, %eax
    pushfq
    orq $0x100, (%rsp)
    popfq
    call *%rdx
cf_finished:
    addq $8, %rsp
    ret
.size cf_run, .-cf_run

.global cf_signed, s_branch, s_false, s_ret_f, s_true, s_ret_t
.type cf_signed, @function
cf_signed:
    cmpl %esi, %edi
s_branch:
    jl s_true
s_false:
    movl $0, %eax
s_ret_f:
    ret
s_true:
    movl $1, %eax
s_ret_t:
    ret
.size cf_signed, .-cf_signed

.global cf_unsigned, u_branch, u_false, u_ret_f, u_true, u_ret_t
.type cf_unsigned, @function
cf_unsigned:
    cmpl %esi, %edi
u_branch:
    jb u_true
u_false:
    movl $0, %eax
u_ret_f:
    ret
u_true:
    movl $1, %eax
u_ret_t:
    ret
.size cf_unsigned, .-cf_unsigned

.global cf_loop, l_test, l_branch, l_body, l_repeat, l_exit
.type cf_loop, @function
cf_loop:
    xorl %eax, %eax
l_test:
    cmpl %edi, %eax
l_branch:
    jae l_exit
l_body:
    addl $1, %eax
l_repeat:
    jmp l_test
l_exit:
    ret
.size cf_loop, .-cf_loop

.section .note.GNU-stack,"",@progbits
