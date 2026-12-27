#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

int main() {
    constexpr std::size_t N = 16 * 1024 * 1024;  // 128 MiB, 8x the L3

    std::vector<std::uint64_t> data(N, 1);

    std::uint64_t sum = 0;

    for (int pass = 0; pass < 100; ++pass) {
        for (std::size_t i = 0; i < N; ++i) {
            sum += data[i];
        }
    }

    std::printf("Checksum: %lu\n", sum);
    return 0;
}
