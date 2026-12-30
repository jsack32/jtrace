"""Emit assembly for run_blocks(laps): code blocks chained by jumps in shuffled order.

Usage: python3 gen.py <total KiB> <block bytes>
Each block is 8-byte NOPs and one jump, padded to <block bytes>. One lap runs
every block exactly once.
"""
import random, sys

total, size = int(sys.argv[1]) * 1024, int(sys.argv[2])
n = total // size
order = list(range(n))
random.Random(12345).shuffle(order)
succ = {order[i]: order[i + 1] for i in range(n - 1)}

print(".text\n.globl run_blocks\n.type run_blocks, @function")
print(f"run_blocks:\n    jmp b{order[0]}\n.size run_blocks, . - run_blocks")
print(".balign 4096\n.globl blocks\n.type blocks, @function\nblocks:")
for i in range(n):
    print(f"b{i}:")
    print(f"    .rept {size // 8 - 2}\n    .byte 0x0f,0x1f,0x84,0x00,0,0,0,0\n    .endr")
    if i in succ:
        print(f"    {{disp32}} jmp b{succ[i]}")
    else:  # last block of the lap
        print(f"    dec %rdi\n    {{disp32}} jnz b{order[0]}\n    ret")
    print(f"    .org b{i} + {size}, 0xcc")
print('.size blocks, . - blocks\n.section .note.GNU-stack,"",@progbits')
