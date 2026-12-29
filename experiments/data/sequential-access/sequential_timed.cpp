// Sequential read of 128 MiB, timing only the traversal. Usage: sequential_timed small|huge
#include <sys/mman.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

int main(int argc, char** argv) {
    if (argc != 2 || (std::strcmp(argv[1], "small") && std::strcmp(argv[1], "huge"))) {
        std::fprintf(stderr, "usage: %s small|huge\n", argv[0]);
        return 2;
    }
    const bool huge = std::strcmp(argv[1], "huge") == 0;

    constexpr std::size_t N = 16 * 1024 * 1024;
    constexpr std::size_t bytes = N * sizeof(std::uint64_t);
    constexpr int passes = 20, trials = 5;

    auto* data = static_cast<std::uint64_t*>(std::aligned_alloc(2 * 1024 * 1024, bytes));
    if (!data || madvise(data, bytes, huge ? MADV_HUGEPAGE : MADV_NOHUGEPAGE)) {
        std::perror("alloc"); return 1;
    }
    std::fill(data, data + N, 1);

    std::uint64_t sum = 0;
    auto traverse = [&](int count) {
        for (int p = 0; p < count; ++p) {
            for (std::size_t i = 0; i < N; ++i) sum += data[i];
            asm volatile("" ::: "memory");  // every pass must re-read memory
        }
    };
    traverse(2);  // warmup

    std::array<double, trials> ns{};
    for (double& r : ns) {
        const auto start = std::chrono::steady_clock::now();
        traverse(passes);
        const std::chrono::duration<double, std::nano> d =
            std::chrono::steady_clock::now() - start;
        r = d.count() / (double(N) * passes);
    }
    if (sum != N * std::uint64_t(2 + passes * trials)) {
        std::fputs("checksum failed\n", stderr); return 1;
    }
    std::sort(ns.begin(), ns.end());
    std::printf("%s: median %.3f ns/load (min %.3f, max %.3f), %.1f GB/s\n",
                argv[1], ns[trials / 2], ns.front(), ns.back(), 8 / ns[trials / 2]);
    std::free(data);
}
