// Runs the generated code blocks for about 3 s.
#include <chrono>
#include <cstdint>
#include <cstdio>

extern "C" void run_blocks(std::uint64_t laps);

int main() {
    run_blocks(100);  // warmup
    std::uint64_t laps = 0;
    const auto start = std::chrono::steady_clock::now();
    std::chrono::duration<double, std::nano> elapsed{};
    do {
        run_blocks(1000);
        laps += 1000;
        elapsed = std::chrono::steady_clock::now() - start;
    } while (elapsed.count() < 3e9);
    std::printf("%.1f ns per lap\n", elapsed.count() / static_cast<double>(laps));
}
