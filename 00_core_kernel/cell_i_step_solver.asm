; ============================================================================
; Spherical_Gear_Euler_504 | 00_core_kernel/cell_i_step_solver.asm
; Branchless 3-step finite state machine (cell_i) -> M504 phase modulator
; ============================================================================
default rel

section .data
    align 32
    global cell_i_template
    cell_i_template:
        dd 1        ; +0  phase           = 1 (вход в точку отсчёта)
        dd 1        ; +4  mod_4           = 1
        dd 0        ; +8  direction       = unpack (0)
        dd 0        ; +12 entropy_arrow   = forward (0)
        dd 2        ; +16 next_unpack     = 2
        dd 0        ; +20 next_archive    = 0 (Пирамида / точка отсчёта)
        dd 3        ; +24 turns_to_close  = 3 (множитель 3 в M504 = 3 * 168)
        dd 0        ; +28 closed          = false (0)

    PHASE_MASK equ 3

section .text
    global step_cell
    global reset_cell

step_cell:
    cmp  dword [rdi+28], 1
    je   .already_closed

    mov  ecx, [rdi+0]
    and  ecx, 1

    mov  eax, [rdi + rcx*4 + 16]
    mov  [rdi+0], eax

    mov  edx, ecx
    xor  edx, 1
    add  [rdi+16], edx

    mov  edx, [rdi+12]
    neg  edx
    xor  eax, edx
    sub  eax, edx
    and  eax, PHASE_MASK
    mov  [rdi+4], eax

    xor  [rdi+12], ecx

    mov  edx, ecx
    xor  edx, 1
    mov  [rdi+8], edx

    mov  edx, eax
    dec  dword [rdi+24]
    jnz  .not_closed

    mov  dword [rdi+28], 1
    mov  eax, 1
    ret

.not_closed:
    xor  eax, eax
    ret

.already_closed:
    mov  edx, [rdi+4]
    mov  eax, 1
    ret

reset_cell:
    vmovdqa ymm0, [cell_i_template]
    vmovdqa [rdi], ymm0
    vzeroupper
    ret
