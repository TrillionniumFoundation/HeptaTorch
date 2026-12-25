# Ordinary F32 NLL cascade predicate -- static capsule

This capsule preserves one change to `classnll3410_forward_reduced` and one new owner19 helper, `capacity_f32_nll_cascade_predicate_r46_v1`. Its input is the frozen seventh-stage owner19, not an earlier independently measured owner.

## Declared local check

From this directory:

```sh
python3 -I -B -S replay_local_static.py --output /tmp/nll-cascade-predicate-local-check
```

The output directory must not already exist and must be outside this namespace. The command uses the Python standard library. It checks the exact LOCK membership, complete before/after functions and owner, original transform and typed verifier, every ordered effect, all source/control inverses, caller guards, and the two recorded ELF objects. It writes `REPORT.json`. The process audit rejects subprocesses and network access. It does not run a compiler, linker, native image, source admission, cold build, Torch, or historical ancestor gate.

`CI_INTERFACE.json` declares the same command and expected report. Its source commit is deliberately unbound; repository publication is a separate action.

## Exact change

Only the seven cascade predicate blocks change. The 16 other target blocks, block signatures, branch destinations, carry additions, FP operations, output writes, errors, and original public ABI stay byte-identical. Each affected block calls the new four-argument, one-bool-result helper. The existing dimensions and batch-mask functions are unchanged.

The original target contains ten dimensions calls. The new source contains three direct target calls, seven calls to the predicate helper, and one dimensions call inside that helper. Expanding the helper at those seven sites preserves the original ten execution positions. These static and dynamic counts are distinct. Both reads of offset 96 remain independent; no dimensions or mask result is cached.

The complete all-u64 proof covers all 23 blocks, 49 opaque/checked events, and 89 events after dimensions expansion. It treats block parameters and each opaque return independently. The accepted caller chain establishes same-input ordinary F32 validity and rank at most two, constructor admission, and successful allocation; the helper is not itself a new public guard. Original Long targets and geometry callees remain unchanged and opaque.

The target changes from 16,423 to 15,486 source bytes; the helper adds 559 bytes. The complete owner changes from 411,324 to 410,988 bytes, including its new export. It has 115 definitions, 227 signatures, 1,031 blocks, and 4,613 IR instructions. All 114 old ABIs, 112 imports, and 113 other definitions stay unchanged. The new local call-stack edge is recorded explicitly. The original 14 limits are retained; no new full-image stack qualification is claimed.

## Recorded two-object measurement

Both original compiler subprocesses completed successfully. The objects are stored as locked zlib/base64 data and are never executed by this runner.

| Measure | Before | After | Difference |
|---|---:|---:|---:|
| Whole owner executable text | 452,511 B | 452,140 B | -371 B |
| Target plus new helper | 17,927 B | 17,556 B | -371 B |
| Object file | 560,368 B | 560,416 B | **+48 B** |
| External relocations | 759 | 759 | 0 |

The after total includes 17,220 B for the target and 336 B for the helper. The object-file increase is preserved. These measurements do not establish linked-image savings, full cold-build success, or behavior qualification.

The exact successful compiler control is retained with nine controller changes, 21 request changes, three launch changes, and 64 source-contract changes relative to its accepted template. Every forward and reverse reconstruction is checked. All eleven original control functions, including `run` and the two bounded anonymous-FIFO windows, stay byte-identical. The original compiler, 120-second child timeout, 330-second outer timeout, 4 GiB outer limit, and all 14 runtime limits are fixed.

## Evidence and identity projection

HIA, transforms, parser, symbolic effects, and recorded object bytes are preserved exactly. Operator paths, job identifiers, nonces, and other runtime identities in metadata use explicit public aliases. Original identity pins describe the frozen private originals; separate projected endpoint pins describe public JSON endpoints. The private archive retains the original six durable files as raw bytes, including actual stdin and complete logs. No uint64 original is rewritten through a JavaScript number.

The original 82-source and 14-client membership is included as pinned context. This small capsule does not restore or admit the complete parent tree. Prior ancestor failures remain in their frozen parent evidence; candidate or packaging failures, if present, are retained in the explicit failure record. No prior behavior score transfers to this candidate.
