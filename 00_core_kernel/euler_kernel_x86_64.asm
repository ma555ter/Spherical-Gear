; Spherical_Gear_Euler_504 | 00_core_kernel/euler_kernel_x86_64.asm
default rel

section .rodata
    M504_PERIOD equ 504
    G168_PERIOD equ 168
    K24_PERIOD  equ 24
    K21_PERIOD  equ 21

section .text
    global euler_m504_step
    global euler_get_subcycles

euler_m504_step:
    mov     eax, edi
    add     eax, esi
    mov     ecx, M504_PERIOD
    mov     edx, eax
    sar     edx, 31
    and     edx, ecx
    add     eax, edx
    mov     edx, eax
    sub     edx, ecx
    cmovge  eax, edx
    ret

euler_get_subcycles:
    mov     eax, edi
    xor     edx, edx
    mov     ecx, K21_PERIOD
    div     ecx
    mov     [rsi+0], edx
    mov     eax, edi
    xor     edx, edx
    mov     ecx, K24_PERIOD
    div     ecx
    mov     [rsi+4], edx
    mov     eax, edi
    xor     edx, edx
    mov     ecx, G168_PERIOD
    div     ecx
    mov     [rsi+8], edx
    ret
