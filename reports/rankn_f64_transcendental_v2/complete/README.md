# Exact2449: all285 rank-N F64 recipes qualified

Source `76a718ad65646b20dc175be2cc4d06cfb8ad72046e9493123446ccb61499e211` and ELF `e31b4c73f980315ad342a4a531d3c403f2c3e5d755dae843b2e315216a015697` completed all285 original F64 recipes, all1995 operations, all65 original-image baseline sessions and the protocol/rollback controls. The complete independent reader consumed all10385 original native files, all2907 complete Owner manifests and all5018 compressed raw blocks. Its11741 observations cover7685845728 logical Owner bytes. Both actual execution and independent replay observed3911 frames and204814032 rollback bytes.

The seven operations are neg, abs, sign, exp, log, sigmoid and tanh. Each has285 calls and2718 observed scalar outputs. All ranks0 through64 and every original nonzero-offset, dense, strided, overlapping, zero-stride, empty, channels-last, special-word, random-word and huge-empty recipe are retained. Three formerly mislabeled huge-empty constructor cases now execute all seven operations and the full release sequence. Every input and previous result retains its complete physical witness; each result owns separate Tensor/Storage/Version identities, survives source release, and is fully reclaimed.

The fixed contract requires exact legacy results, at most2 ULP for nonzero finite new-math values, exact signed zero and infinity, and matching NaN classification. NaN payload, sign and quiet-bit differences remain separately counted in the original reports and qualification index. This is not an all-bitwise claim for transcendental functions. Every observed output metadata field remains exact. Actual private Torch made all1995 independent reference calls, with whole before/after custody for17482 installed files and12567 official-wheel members.

## Original failures remain original failures

The frozen v1 gate passed282 mathematical/lifecycle cases and failed its final three historical constructor-refusal assertions because the current image actually accepted the inputs. Its original native FAIL and outer OPEN report remain intact. The separate v2 population excludes no recipe and completed285 native cases.

The frozen v2 independent reader then failed because its historical Session required a positive Owner extent before the newly captured initialization frame. The v3 reader admits exactly one zero-pointer, zero-length Owner per session, before the complete empty initialization packet only. It binds the original PID, live flag, packet/response bytes, empty digest and complete empty Owner manifest. All later observations use the whole original positive-pointer/extent reader. All351 sessions and eight invalid-initialization controls passed. The original v2 reader FAIL and outer OPEN report remain intact; the separate v3 report carries the complete replay PASS.

## Complete reports and source

The ten `.json.gz.base64` files contain every byte of the original JSON reports, including all failed/open histories, actual reference, complete native and pure results, and initialization controls. `qualification-index.json` binds each textual envelope, compressed stream and original JSON separately. Run `restore_reports.py` with this directory and a fresh output directory to recover all ten originals. The accompanying transfer receipt binds complete remote reads to fixed versions and whole SHA256, not excerpts. No native or oracle outputs were recomputed for transport.

Producer sources are in `tests/rankn_f64_transcendental_v1`, `tests/rankn_f64_transcendental_v2` and `tests/rankn_f64_transcendental_replay_v3`. All original raw physical records remain in the paths recorded by the index. This publication does not claim that every raw Owner archive has separately been copied to Library.

This qualification covers the stated noAD contract on the exact2449 image. The combined2479 candidate and subsequent F64 autograd extensions require their own same-image tests. This result does not establish all-PyTorch completion or promote the default runtime.
