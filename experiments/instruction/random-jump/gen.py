"""Emit assembly for run_blocks(jumps, seed): 64 B blocks that jump to a random block.

Usage: python3 gen.py <total KiB>   (must give a power-of-two number of blocks)
Returns the generator state, to seed the next call. No data is loaded.
"""
import sys

n = int(sys.argv[1]) * 1024 // 64
assert n & (n - 1) == 0

def next_target():  # xorshift64 in %rsi, block address into %rax
    step = "".join(f"    mov %rsi, %rax\n    {op} ${k}, %rax\n    xor %rax, %rsi\n"
                   for op, k in (("shl", 13), ("shr", 7), ("shl", 17)))
    return (step + f"    mov %esi, %eax\n    and ${n - 1}, %eax\n"
            "    shl $6, %eax\n    add %rdx, %rax\n")

print(".text\n.globl run_blocks\n.type run_blocks, @function\nrun_blocks:")
print("    lea blocks(%rip), %rdx")
print(next_target() + "    jmp *%rax\n.size run_blocks, . - run_blocks")
print(".balign 4096\nblocks:")
for i in range(n):
    print(f"b{i}:\n" + next_target() + "    dec %rdi\n    {disp32} jz done\n    jmp *%rax")
    print(f"    .org b{i} + 64, 0xcc")
print("done:\n    mov %rsi, %rax\n    ret")
print('.section .note.GNU-stack,"",@progbits')
