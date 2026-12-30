// The hot-jumpy program, timing each region so the true share of time is known.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <numeric>
#include <random>
#include <utility>
#include <vector>
#include <x86intrin.h>

extern "C" void hot(std::uint64_t iters);
extern "C" void cold_straight();
extern "C" void cold_jumpy();
extern "C" std::uint64_t hot_jumpy_fixed(std::uint64_t jumps, std::uint64_t seed);
extern "C" std::uint64_t hot_jumpy_random(std::uint64_t jumps, std::uint64_t seed);

struct alignas(64) Node {
    Node* next;
};

// Tiny code, each load waiting for the last: stalls on data, not on instructions.
extern "C" __attribute__((noinline)) Node* data_chase(Node* p, int steps) {
    for (int i = 0; i < steps; ++i) p = p->next;
    return p;
}

int main() {
    std::vector<Node> nodes(1 << 20);  // 64 MiB, linked as one random cycle
    {
        std::vector<std::uint32_t> order(nodes.size());
        std::iota(order.begin(), order.end(), 0u);
        std::mt19937_64 shuffle_rng(999);
        for (std::size_t i = order.size() - 1; i > 0; --i) std::swap(order[i], order[shuffle_rng() % i]);
        for (std::size_t i = 0; i < nodes.size(); ++i) nodes[i].next = &nodes[order[i]];
    }
    Node* cursor = &nodes[0];
    std::mt19937_64 rng(12345);
    std::uint64_t rounds = 0, state = 0x9e3779b97f4a7c15ULL;
    std::uint64_t ticks[6] = {};
    // lfence makes the timer wait for earlier work, so a region's last loads are
    // not charged to the next region.
    const auto now = [] {
        _mm_lfence();
        const std::uint64_t t = __rdtsc();
        _mm_lfence();
        return t;
    };
    const auto timed = [&](int region, auto&& run) {
        const std::uint64_t before = now();
        run();
        ticks[region] += now() - before;
    };
    const auto start = std::chrono::steady_clock::now();
    std::chrono::duration<double> elapsed{};
    do {
        for (int i = 0; i < 100; ++i) {
            const std::uint64_t iters = 32 + (rng() & 63);  // varies, so sampling cannot lock step
            const std::uint64_t jumps = 1536 + (rng() & 1023);
            timed(0, [&] { hot(iters); });
            timed(1, [] { cold_straight(); });
            timed(2, [] { cold_jumpy(); });
            timed(3, [&] { hot_jumpy_fixed(jumps, state); });
            timed(4, [&] { state = hot_jumpy_random(jumps, state); });
            timed(5, [&] { cursor = data_chase(cursor, 100); });
        }
        rounds += 100;
        elapsed = std::chrono::steady_clock::now() - start;
    } while (elapsed.count() < 3.0);
    std::printf("rounds %llu us_per_round %.2f state %llx\n",
                static_cast<unsigned long long>(rounds),
                elapsed.count() * 1e6 / static_cast<double>(rounds),
                static_cast<unsigned long long>(state ^ static_cast<std::uint64_t>(cursor - nodes.data())));
    const char* names[6] = {"hot", "cold_straight", "cold_jumpy", "jumpy_fixed", "jumpy_random", "data_chase"};
    double total = 0;
    for (const auto t : ticks) total += static_cast<double>(t);
    for (int i = 0; i < 6; ++i) {
        std::printf("time %s %.1f\n", names[i], 100.0 * static_cast<double>(ticks[i]) / total);
    }
}
