// Randomized dependent-load chase. Usage: pointer_chasing small|huge
#include <sys/mman.h>

#include <chrono>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <numeric>
#include <random>
#include <string>
#include <utility>
#include <vector>

struct alignas(64) Node { std::uint64_t next; };  // one node per cache line

int main(int argc, char** argv) {
    if (argc != 2 || (std::strcmp(argv[1], "small") && std::strcmp(argv[1], "huge"))) {
        std::fprintf(stderr, "usage: %s small|huge\n", argv[0]);
        return 2;
    }
    const bool huge = std::strcmp(argv[1], "huge") == 0;

    constexpr std::size_t bytes = 128 * 1024 * 1024;
    constexpr std::size_t n = bytes / sizeof(Node);
    constexpr std::size_t hops = 8 * n;  // whole cycles, so we must end at 0
    constexpr int trials = 5;

    auto* nodes = static_cast<Node*>(std::aligned_alloc(2 * 1024 * 1024, bytes));
    if (!nodes) { std::perror("aligned_alloc"); return 1; }
    // Must be set before the memory is first touched.
    if (madvise(nodes, bytes, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE)) {
        std::perror("madvise"); return 1;
    }

    {   // Sattolo: a permutation forming a single cycle
        std::vector<std::uint64_t> next(n);
        std::iota(next.begin(), next.end(), 0);
        std::mt19937_64 rng(12345);
        for (std::size_t i = n - 1; i > 0; --i) {
            std::uniform_int_distribution<std::size_t> dist(0, i - 1);
            std::swap(next[i], next[dist(rng)]);
        }
        for (std::size_t i = 0; i < n; ++i) nodes[i].next = next[i];
    }

    std::ifstream smaps("/proc/self/smaps_rollup");
    for (std::string line; std::getline(smaps, line);)
        if (line.rfind("AnonHugePages:", 0) == 0) std::puts(line.c_str());

    std::uint64_t idx = 0;
    for (std::size_t i = 0; i < n; ++i) idx = nodes[idx].next;  // warmup
    if (idx != 0) { std::fputs("chain check failed\n", stderr); return 1; }

    for (int t = 0; t < trials; ++t) {
        const auto start = std::chrono::steady_clock::now();
        for (std::size_t i = 0; i < hops; ++i) idx = nodes[idx].next;
        const auto stop = std::chrono::steady_clock::now();
        const std::chrono::duration<double, std::nano> ns = stop - start;
        std::printf("%s trial %d: %.2f ns/load (end=%lu)\n",
                    argv[1], t, ns.count() / hops, idx);
    }
    std::free(nodes);
}
