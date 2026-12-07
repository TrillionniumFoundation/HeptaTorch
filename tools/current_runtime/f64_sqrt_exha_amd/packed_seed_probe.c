/* Verify the packed instruction actually used by EXHA against the independently
 * captured scalar primitive table on the complete normalized input domain.
 * No Torch or MKL function is called. */
#include <emmintrin.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    uint32_t seeds[8192];
    if (fread(seeds, sizeof(seeds), 1, stdin) != 1 || fgetc(stdin) != EOF) return 2;
    uint64_t checked = 0;
    for (uint32_t bucket = 0; bucket < 8192; ++bucket) {
        uint32_t base = UINT32_C(0x3f800000) + (bucket << 11);
        for (uint32_t offset = 0; offset < 2048; offset += 4) {
            uint32_t input[4] = {base + offset, base + offset + 1,
                                 base + offset + 2, base + offset + 3};
            float lanes[4], answer[4];
            uint32_t result[4];
            memcpy(lanes, input, sizeof(lanes));
            _mm_storeu_ps(answer, _mm_rsqrt_ps(_mm_loadu_ps(lanes)));
            memcpy(result, answer, sizeof(result));
            for (unsigned lane = 0; lane < 4; ++lane) {
                if (result[lane] != seeds[bucket]) return 3;
                ++checked;
            }
        }
    }
    if (checked != UINT64_C(16777216)) return 4;
    puts("{\"instruction\":\"RSQRTPS\",\"independent_rsqrt_inputs\":16777216,\"buckets\":8192,\"all_words_equal_scalar_table\":true,\"torch_sqrt_called\":false}");
    return 0;
}
