// Pointer chase over one working set for about 3 s. Usage: chase_size <KiB>
#include <sys/mman.h>

#include <chrono>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <random>
#include <utility>
#include <vector>

struct alignas(64) Node { std::uint64_t next; };

[[gnu::noinline]] std::uint64_t chase(const Node* nodes, std::uint64_t idx, std::size_t hops) {
    for (std::size_t i = 0; i < hops; ++i) idx = nodes[idx].next;
    return idx;
}

int main(int argc, char** argv) {
    const std::size_t kib = argc == 2 ? std::strtoull(argv[1], nullptr, 10) : 0;
    if (kib == 0) { std::fputs("usage: chase_size <KiB>\n", stderr); return 1; }
    const std::size_t bytes = kib * 1024, n = bytes / sizeof(Node);
    constexpr std::size_t align = 2 * 1024 * 1024;
    const std::size_t len = (bytes + align - 1) / align * align;

    auto* nodes = static_cast<Node*>(std::aligned_alloc(align, len));
    if (!nodes || madvise(nodes, len, MADV_HUGEPAGE)) { std::perror("alloc"); return 1; }

    // order[i] = i-th node visited; a random order makes a single random cycle.
    std::vector<std::uint64_t> order(n);
    std::iota(order.begin(), order.end(), 0);
    std::shuffle(order.begin(), order.end(), std::mt19937_64(12345));
    for (std::size_t i = 0; i < n; ++i) nodes[order[i]].next = order[(i + 1) % n];

    std::uint64_t idx = chase(nodes, order[0], n);  // warmup, one full cycle
    std::size_t hops = n;
    const auto start = std::chrono::steady_clock::now();
    std::chrono::duration<double> elapsed{};
    do {
        idx = chase(nodes, idx, 1u << 20);
        hops += 1u << 20;
        elapsed = std::chrono::steady_clock::now() - start;
    } while (elapsed.count() < 3.0);

    if (idx != order[hops % n]) { std::fputs("chain check failed\n", stderr); return 1; }
    std::printf("%zu KiB: %.2f ns per load\n", kib,
                elapsed.count() * 1e9 / static_cast<double>(hops - n));
    std::free(nodes);
}
