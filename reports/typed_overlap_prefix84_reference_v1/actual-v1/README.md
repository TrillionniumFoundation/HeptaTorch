# Actual fixed PyTorch prefix84 reference

The unique reference job `1a2874872cc-774e-42b6` completed with exit 0, 236 stdout bytes, zero stderr bytes and both original EOF observations. The exact original producer is 15,460 bytes with SHA256 `873f6e2e967dfe225e898365750f7448ce663614ab7a0b5e292f014f722a46da`.

The report contains all 84 cases and 252 backward calls: seven overlapping leaf layouts, two distinct views starting at physical offset zero, two dtypes and three seed patterns. All original leaf capacities remain unchanged. It records both retained clones, all three backwards, the clear after step 1, all held Tensor and StorageImpl identity matrices, full physical and logical values, Versions and unchanged inputs.

The report status is `PASS_FIXED_TORCH_TYPED_OVERLAP_PREFIX84_OBSERVATIONS_ONLY`. Its actual `candidate2960_qualified`, `candidate2954_qualified`, `native_HIA_executed`, `numerical_qualification_granted` and `entire_reference_environment_qualification_claimed` fields are false. No native image was run by this reference or by the archive reader.

## Complete originals

- `report.json.gz`: 226,908 bytes, SHA256 `4f57232c2140b720ef4d9db9b39d8987b8c3bcef92d4788cd102d9c1b8f66b7a`.
- Entire uncompressed report: 8,553,577 bytes, SHA256 `d43450bdd8100719db42273f0e6dc70293c8a75f62de59fca0322839e5bd7d15`.
- Complete original ZIP: 272,001 bytes, SHA256 `077613cdc8fa31a70e64446a54d57c2e6112208b9fa9e9bb91d412033cc52954`.
- ZIP has all 25 original members. Its remote fixed path is `/tmp/heptatorch-overlap-prefix84-preservation-c10d-v1/HeptaTorch_OverlapPrefix84_FixedTorch_CompleteOriginals_v1.zip`.

Preservation job `1a2874cc444-774e-42cb` completed with exit 0. The complete manifest and preservation summary were first published in commit `81983443325aac48589fd9ccba2e6594a13f9832`. The ZIP includes the complete original source-only publication, including the first failed source deriver and its exact one-bracket correction; these historical results are unchanged.

The transfer used the same immutable remote file version. Two 64 KiB read requests timed out; smaller sequential 16 KiB reads completed the same file, preserving one intervening SSH255 error. No reference or preservation process was restarted. The full ZIP SHA, all member SHA256 values and modes, ZIP CRCs, complete gzip CRC and EOF, full report SHA, population, scope flags and the recorded seven-core/wheel qualification were verified in V8 while the cloud OS executor was offline. `complete-archive-reader.js` is the exact reusable ordinary-byte reader, and its exact rerun produced the same complete result. The reader does not re-execute Torch or claim to re-open the remote seven core files.

## Visible common-origin boundary

The additional leaf `rank6_visible_vector_boundary` has shape [2,2,2,2,2,2], strides [1,1,2,4,8,16], base offset 1 and capacity 37 words. Relative physical key 31 occurs at logical indices 31 and 47. With a view starting at offset 0 it lies at common physical position 32. For both BF16 views, the first mixed-special incoming and leaf gradient words at that position are the observed `0x7fc0`; first/second/post-clear leaf Versions are 0, 1 and 0. The complete four dtype/view witness rows remain in `visible-key31-actual-words.json`. They are diagnostics and never replace or alter the original report expectations.

Source derivation and the complete prior 216 producer remain in the earlier `source-v1` publication. Native2960 acceptance, original108, original216, original876 and any broader runtime qualification remain independent tasks.
