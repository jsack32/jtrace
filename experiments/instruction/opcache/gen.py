"""24 KiB of code in 1 KiB blocks chained in shuffled order. Usage: gen.py <nop bytes>

8-byte NOPs: about 3K instructions, fits the op cache (4K ops).
4-byte NOPs: about 6K instructions, does not. Same bytes and lines either way,
and both fit the 32 KiB instruction cache.
"""
import random, sys

width = int(sys.argv[1])
nop = {4: "0x0f,0x1f,0x40,0x00", 8: "0x0f,0x1f,0x84,0x00,0,0,0,0"}[width]
n = 24
order = list(range(n))
random.Random(12345).shuffle(order)
succ = {order[i]: order[i + 1] for i in range(n - 1)}

print(".text\n.globl run_blocks\n.type run_blocks, @function")
print(f"run_blocks:\n    jmp .Lb{order[0]}\n.size run_blocks, . - run_blocks")
print(".balign 4096\n.globl blocks\n.type blocks, @function\nblocks:")
for i in range(n):
    print(f".Lb{i}:\n    .rept {1008 // width}\n    .byte {nop}\n    .endr")
    if i in succ:
        print(f"    {{disp32}} jmp .Lb{succ[i]}")
    else:
        print(f"    dec %rdi\n    {{disp32}} jnz .Lb{order[0]}\n    ret")
    print(f"    .org .Lb{i} + 1024, 0xcc")
print('.size blocks, . - blocks\n.section .note.GNU-stack,"",@progbits')
