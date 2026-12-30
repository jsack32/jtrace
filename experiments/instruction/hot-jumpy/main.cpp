// The hot-cold program plus two hot, jumpy regions.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <random>

extern "C" void hot(std::uint64_t iters);
extern "C" void cold_straight();
extern "C" void cold_jumpy();
extern "C" std::uint64_t hot_jumpy_fixed(std::uint64_t jumps, std::uint64_t seed);
extern "C" std::uint64_t hot_jumpy_random(std::uint64_t jumps, std::uint64_t seed);

int main() {
    std::mt19937_64 rng(12345);
    std::uint64_t rounds = 0, state = 0x9e3779b97f4a7c15ULL;
    const auto start = std::chrono::steady_clock::now();
    std::chrono::duration<double> elapsed{};
    do {
        for (int i = 0; i < 100; ++i) {
            hot(32 + (rng() & 63));  // varying length, so sampling cannot lock step
            cold_straight();
            cold_jumpy();
            const std::uint64_t jumps = 1536 + (rng() & 1023);
            hot_jumpy_fixed(jumps, state);
            state = hot_jumpy_random(jumps, state);
        }
        rounds += 100;
        elapsed = std::chrono::steady_clock::now() - start;
    } while (elapsed.count() < 3.0);
    std::printf("rounds %llu us_per_round %.2f state %llx\n",
                static_cast<unsigned long long>(rounds),
                elapsed.count() * 1e6 / static_cast<double>(rounds),
                static_cast<unsigned long long>(state));
}
