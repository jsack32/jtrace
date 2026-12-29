// Pointer chase over increasing working sets. Writes CSV to stdout.
#include <sys/mman.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <numeric>
#include <random>
#include <string>
#include <utility>
#include <vector>

struct alignas(64) Node { std::uint64_t next; };

static std::size_t huge_kib() {
    std::ifstream f("/proc/self/smaps_rollup");
    for (std::string key; f >> key;)
        if (key == "AnonHugePages:") { std::size_t v = 0; f >> v; return v; }
    return 0;
}

static bool run(std::size_t bytes, bool huge) {
    constexpr std::size_t align = 2 * 1024 * 1024;
    constexpr std::size_t min_hops = 1u << 24;
    const std::size_t n = bytes / sizeof(Node);
    const std::size_t len = (bytes + align - 1) / align * align;

    // Fresh mapping each time, so madvise applies before first touch.
    void* raw = mmap(nullptr, len + align, PROT_READ | PROT_WRITE,
                     MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (raw == MAP_FAILED) { std::perror("mmap"); return false; }
    const auto addr = (reinterpret_cast<std::uintptr_t>(raw) + align - 1) / align * align;
    auto* nodes = reinterpret_cast<Node*>(addr);
    if (madvise(nodes, len, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE)) {
        std::perror("madvise"); return false;
    }

    {   // Sattolo: a single cycle
        std::vector<std::uint64_t> next(n);
        std::iota(next.begin(), next.end(), 0);
        std::mt19937_64 rng(12345);
        for (std::size_t i = n - 1; i > 0; --i) {
            std::uniform_int_distribution<std::size_t> dist(0, i - 1);
            std::swap(next[i], next[dist(rng)]);
        }
        for (std::size_t i = 0; i < n; ++i) nodes[i].next = next[i];
    }
    const std::size_t in_huge = huge_kib();

    const std::size_t hops = (min_hops + n - 1) / n * n;  // whole cycles
    std::uint64_t idx = 0;
    for (std::size_t i = 0; i < hops; ++i) idx = nodes[idx].next;  // warmup

    std::array<double, 5> ns{};
    for (double& r : ns) {
        const auto start = std::chrono::steady_clock::now();
        for (std::size_t i = 0; i < hops; ++i) idx = nodes[idx].next;
        const std::chrono::duration<double, std::nano> d =
            std::chrono::steady_clock::now() - start;
        r = d.count() / hops;
    }
    munmap(raw, len + align);
    if (idx != 0) { std::fputs("chain check failed\n", stderr); return false; }

    std::sort(ns.begin(), ns.end());
    std::printf("%zu,%s,%.2f,%.2f,%.2f,%zu\n", bytes / 1024,
                huge ? "huge" : "small", ns[2], ns[0], ns[4], in_huge);
    std::fflush(stdout);
    return true;
}

int main() {
    std::puts("kib,pages,median_ns,min_ns,max_ns,anon_huge_kib");
    for (std::size_t base = 16 * 1024; base <= 256u * 1024 * 1024; base *= 2)
        for (std::size_t bytes : {base, base + base / 2}) {
            if (bytes > 256u * 1024 * 1024) break;
            for (bool huge : {false, true})
                if (!run(bytes, huge)) return 1;
        }
}
