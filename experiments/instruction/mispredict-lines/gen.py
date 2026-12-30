"""Emit assembly for run_blocks(jumps, seed): 1 KiB straight-line blocks, random jumps.

128 blocks, each in a 2 KiB slot; the second KiB never runs. Blocks jump with a
call/ret pair, so the mispredicted path runs on from the call, into the gap,
instead of fetching some other block.
"""
n, nops = 128, 119

def next_target():  # xorshift64 in %rsi, block address into %rax
    step = "".join(f"    mov %rsi, %rax\n    {op} ${k}, %rax\n    xor %rax, %rsi\n"
                   for op, k in (("shl", 13), ("shr", 7), ("shl", 17)))
    return (step + f"    mov %esi, %eax\n    and ${n - 1}, %eax\n"
            "    shl $11, %eax\n    add %rdx, %rax\n")

print(".text\n.globl run_blocks\n.type run_blocks, @function\nrun_blocks:")
print("    lea blocks(%rip), %rdx")
print(next_target() + "    jmp *%rax\n.size run_blocks, . - run_blocks")
print(".balign 4096\nblocks:")
for i in range(n):
    print(f"b{i}:\n    .rept {nops}\n    .byte 0x0f,0x1f,0x84,0x00,0,0,0,0\n    .endr")
    print(next_target() + "    dec %rdi\n    {disp32} jz done")
    # The mispredicted return lands on int3; no loop, so nothing is refetched.
    print("    call 2f\n    int3\n2:  mov %rax, (%rsp)\n    ret")
    print(f"    .org b{i} + 1024, 0xcc\n    .org b{i} + 2048, 0xcc")
print("done:\n    mov %rsi, %rax\n    ret")
print('.section .note.GNU-stack,"",@progbits')
