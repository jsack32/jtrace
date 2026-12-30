// Runs random-jump blocks for about 3 s.
#include <chrono>
#include <cstdint>
#include <cstdio>

extern "C" std::uint64_t run_blocks(std::uint64_t jumps, std::uint64_t seed);

int main() {
    constexpr std::uint64_t batch = 1u << 20;
    std::uint64_t state = run_blocks(batch, 0x9e3779b97f4a7c15ULL);  // warmup
    std::uint64_t blocks = batch;
    const auto start = std::chrono::steady_clock::now();
    std::chrono::duration<double> elapsed{};
    do {
        state = run_blocks(batch, state);
        blocks += batch;
        elapsed = std::chrono::steady_clock::now() - start;
    } while (elapsed.count() < 3.0);
    std::printf("blocks %llu ns_per_block %.2f state %llx\n",
                static_cast<unsigned long long>(blocks),
                elapsed.count() * 1e9 / static_cast<double>(blocks - batch),
                static_cast<unsigned long long>(state));
}
