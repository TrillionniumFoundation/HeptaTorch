# Actual Half empty-view backward: 348 cases

Fixed CPU PyTorch2.15.0 executed all348 cases and696 backward calls in original job `1a286be326a-774e-3d0a`: exit0,304 stdout bytes and0 stderr bytes, both complete EOF. Eighteen exact source changes invert to the complete earlier9,021-byte BF16 producer. This separate Half population combines29 retained leaf layouts, two empty-view shapes and six raw-bit patterns; earlier BF16 results remain unchanged.

Layouts cover rank1 lengths31/32/33/63/64/65 with strides1/2/3, the injective rank6 hole layout, four2D dense transposes and six3D dense outer transposes. All leaf offsets are1. Each leaf receives a clone backward and then an empty as_strided/clone backward. Patterns include positive/negative signaling and quiet NaNs with payload, infinities, signed zeros, subnormals and finite words.

All348 first gradients preserve their exact seed words. The second accumulation follows Half x+positive-zero: NaNs retain sign and payload with the quiet bit set, negative zero becomes positive zero, and other tested words remain unchanged. This differs from the separate BF16 vector canonicalization observation. The independent integer-only verifier checks all34,224 first and34,224 second gradient words, both incoming gradients and every recorded physical gradient word, layout and Version. The population contains12,128 signaling-NaN words and356 negative-zero words.

Dense leaf gradients retain their input strides and have Version1 then2. Hole-layout leaves receive canonical contiguous gradients with Version0 then1. Empty backward delivers canonical contiguous zero incoming gradients. The full producer source inverse is checked; the independent readback executes no Torch or native HIA.

`report.json.gz` preserves the entire unmodified6,561,321-byte original report, SHA256 `c23663e17d15e0e2574e184c1ab132412f8d657f345956dc6bba7fe70cab5972`. The gzip is77,635 bytes, SHA256 `42ca46a890c8c72d6144117db5115b31dae5d80e81eb0999ec4d3942b5dc7ee8`; full CRC, EOF and decoded SHA were checked. Raw JSON remains at `/tmp/heptatorch-f16-empty348-c10d-v1/report.json` on desktop.

The collector verifies the complete fixed official wheel and seven complete loaded core members against their wheel entries before and after all cases. It records CPython3.12.3, AVX2 and one intra/inter-op thread. It does not claim whole installed-environment qualification. These reference observations do not qualify a HIA image; separate native execution remains required.
