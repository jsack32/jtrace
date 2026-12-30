// Alternates a hot loop with two code regions too big for the instruction cache.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <random>

extern "C" void hot(std::uint64_t iters);
extern "C" void cold_straight();
extern "C" void cold_jumpy();

int main() {
    std::mt19937_64 rng(12345);
    std::uint64_t rounds = 0;
    const auto start = std::chrono::steady_clock::now();
    std::chrono::duration<double> elapsed{};
    do {
        for (int i = 0; i < 100; ++i) {
            hot(32 + (rng() & 63));  // varying length, so sampling cannot lock step
            cold_straight();
            cold_jumpy();
        }
        rounds += 100;
        elapsed = std::chrono::steady_clock::now() - start;
    } while (elapsed.count() < 3.0);
    std::printf("rounds %llu us_per_round %.2f\n", static_cast<unsigned long long>(rounds),
                elapsed.count() * 1e6 / static_cast<double>(rounds));
}
