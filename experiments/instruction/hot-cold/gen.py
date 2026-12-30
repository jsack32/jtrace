"""Three code regions with known instruction cache behaviour, separated by gaps.

hot(iters)      4 KiB straight-line loop: stays cached, should not be blamed.
cold_straight() 128 KiB in 1 KiB straight-line blocks, shuffled cycle: misses.
cold_jumpy()    128 KiB in 64 B blocks, shuffled cycle: misses.
Block labels start with .L so samples resolve to the region's name.
"""
import random

NOP = "    .byte 0x0f,0x1f,0x84,0x00,0,0,0,0"

def start(name):
    print(f".balign 4096\n.globl {name}\n.type {name}, @function\n{name}:")

def end(name):
    print(f".size {name}, . - {name}")

def gap(name):  # never executed; catches fetches that run past a region
    start(name)
    print("    .fill 16384, 1, 0xcc")
    end(name)

def chain(name, tag, total, size):
    n = total // size
    order = list(range(n))
    random.Random(12345).shuffle(order)
    succ = {order[i]: order[i + 1] for i in range(n - 1)}
    start(name)
    print(f"    jmp .L{tag}{order[0]}\n    .balign 1024")
    for i in range(n):
        print(f".L{tag}{i}:\n    .rept {size // 8 - 1}\n{NOP}\n    .endr")
        print(f"    {{disp32}} jmp .L{tag}{succ[i]}" if i in succ else "    ret")
        print(f"    .org .L{tag}{i} + {size}, 0xcc")
    end(name)

print(".text")
start("hot")
print(f"1:\n    .rept 511\n{NOP}\n    .endr\n    dec %rdi\n    jnz 1b\n    ret")
end("hot")
gap("gap1")
chain("cold_straight", "s", 128 * 1024, 1024)
gap("gap2")
chain("cold_jumpy", "j", 128 * 1024, 64)
gap("gap3")
print('.section .note.GNU-stack,"",@progbits')
