// K independent pointer chains over one 128 MiB cycle, 2 MiB pages. Writes CSV.
#include <sys/mman.h>

#include <algorithm>
#include <array>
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

constexpr std::size_t bytes = 128 * 1024 * 1024;
constexpr std::size_t n = bytes / sizeof(Node);
constexpr std::size_t total_loads = 8 * n;
constexpr int trials = 5;

template <std::size_t... I>
[[gnu::noinline]] void chase(const Node* nodes, std::uint64_t* pos, std::size_t steps,
                             std::index_sequence<I...>) {
    std::array<std::uint64_t, sizeof...(I)> p{pos[I]...};
    for (std::size_t s = 0; s < steps; ++s)
        ((p[I] = nodes[p[I]].next), ...);  // fully unrolled
    ((pos[I] = p[I]), ...);
}

template <std::size_t K>
static void run(const Node* nodes, const std::vector<std::uint64_t>& order) {
    constexpr std::size_t steps = total_loads / K;
    std::array<std::uint64_t, K> pos{};
    for (std::size_t k = 0; k < K; ++k) pos[k] = order[k * (n / K)];  // evenly spaced

    std::array<double, trials> ns{};
    for (double& r : ns) {
        const auto start = std::chrono::steady_clock::now();
        chase(nodes, pos.data(), steps, std::make_index_sequence<K>{});
        const std::chrono::duration<double, std::nano> d =
            std::chrono::steady_clock::now() - start;
        r = d.count() / (steps * K);
    }
    // Every chain must be exactly where the cycle order says.
    for (std::size_t k = 0; k < K; ++k)
        if (pos[k] != order[(k * (n / K) + trials * steps) % n]) {
            std::fputs("chain check failed\n", stderr);
            std::exit(1);
        }
    std::sort(ns.begin(), ns.end());
    std::printf("%zu,%.2f,%.2f,%.2f\n", K, ns[trials / 2], ns.front(), ns.back());
    std::fflush(stdout);
}

int main() {
    auto* nodes = static_cast<Node*>(std::aligned_alloc(2 * 1024 * 1024, bytes));
    if (!nodes || madvise(nodes, bytes, MADV_HUGEPAGE)) { std::perror("alloc"); return 1; }

    // order[i] = i-th node visited; a random order makes a single random cycle.
    std::vector<std::uint64_t> order(n);
    std::iota(order.begin(), order.end(), 0);
    std::shuffle(order.begin(), order.end(), std::mt19937_64(12345));
    for (std::size_t i = 0; i < n; ++i) nodes[order[i]].next = order[(i + 1) % n];

    std::puts("chains,median_ns_per_load,min,max");
    run<1>(nodes, order);  run<2>(nodes, order);  run<4>(nodes, order);
    run<8>(nodes, order);  run<12>(nodes, order); run<14>(nodes, order);
    run<16>(nodes, order); run<20>(nodes, order); run<24>(nodes, order);
    run<28>(nodes, order); run<32>(nodes, order); run<48>(nodes, order);
    std::free(nodes);
}
