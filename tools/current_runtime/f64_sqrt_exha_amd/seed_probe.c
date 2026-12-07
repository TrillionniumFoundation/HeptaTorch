/* Exhaustive capture of an independent hardware primitive, not Torch sqrt.
 * Exactly every positive F32 word in [1, 4) is evaluated by RSQRTSS. Every
 * member of each 2,048-word bucket must agree before its seed is emitted.
 * The compiler must not replace the intrinsic by a library approximation.
 */
#include <emmintrin.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static uint32_t reciprocal_root(uint32_t word) {
    float input, output;
    uint32_t result;
    memcpy(&input, &word, 4);
    output = _mm_cvtss_f32(_mm_rsqrt_ss(_mm_set_ss(input)));
    memcpy(&result, &output, 4);
    return result;
}

int main(void) {
    uint32_t seeds[8192];
    uint64_t checked = 0;
    for (uint32_t bucket = 0; bucket < 8192; ++bucket) {
        uint32_t base = UINT32_C(0x3f800000) + (bucket << 11);
        seeds[bucket] = reciprocal_root(base);
        for (uint32_t offset = 0; offset < 2048; ++offset) {
            if (reciprocal_root(base + offset) != seeds[bucket]) return 2;
            ++checked;
        }
    }
    if (checked != UINT64_C(16777216)) return 3;
    if (fwrite(seeds, sizeof(seeds), 1, stdout) != 1) return 4;
    fprintf(stderr, "{\"independent_rsqrt_inputs\":16777216,\"buckets\":8192,\"bucket_width\":2048,\"all_bucket_members_equal\":true,\"torch_sqrt_called\":false}\n");
    return 0;
}
