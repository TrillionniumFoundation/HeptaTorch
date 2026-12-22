# Original 2130 numerical and 14 protocol checks for the Node12 image

This entry executes the original 2080 tensor-memory cases, 34 Saved/version cases, 16 layout-warning cases and 14 declared protocol controls against explicitly supplied cold-build products. It preserves every original observer, reference, comparison field, error comparison and lifetime check. It does not invoke Torch or rebuild the source.

## Invoke

Run from a complete checkout containing the fixed finite assets and supervisor helpers named in INPUTS.json:

```sh
python3 -I -S -B tools/current_runtime/node12_original2130_check_r40_v1/run.py \
  --inputs-sha256 07e2ca6e9ee9ba4649b9c77644e414feba3141534090a8a5dcf44c36571d7695 \
  --products /absolute/new-products.json \
  --products-sha256 FULL_SHA256_OF_THAT_DESCRIPTOR \
  --output /absolute/absent-validation-output \
  --timeout 900
```

The output must be absent, have an existing parent, and be outside the checkout. The entry rejects optimized Python before writing output. Relative products paths, wrong input hashes, mismatched product bytes and existing outputs are rejected.

## Bind the caller's actual cold build

The products descriptor has schema `heptatorch.node12.original2130.products.r40.v1`, a `products` object with exactly `image`, `runtime`, `manifest`, `build`, and a `cold_report` object. Every row has an absolute `path`, complete `bytes`, and full `sha256`. The four product files must share one directory.

Three content identities and the complete 13-module companion are fixed:

| Product | Bytes | SHA256 |
| --- | ---: | --- |
| heptatorch | 14925824 | 8f2cedd0ccc0ba50d188deaa60d8e209d7651beff557aa0a408a750578bfb5a9 |
| runtime.hepta | 13004017 | d9e37c41c2a1a289bda91c031a0cded68802b066505ba15f51b2b6dae3294bea |
| manifest.json | 7785 | cab7b0305b5095e71750da94af31962b30b003705b1d46a358ecdf019f2bf397 |
| CLIENT_INPUTS.json | 1649 | ae5fe02955939df509d74273e202a8162f56ebe856966031bff6a95c600707d3 |

The caller measures its own newly created build.json and cold report. No historical build.json digest is a target constant. The entry checks the caller-pinned build digest against the matching report, then verifies all 45 whole products, all 41 object files, all 42 actual compiler/linker exits and EOFs, all build inputs, all 14 unchanged limits, and the 32768 external-call census. File bytes and all nine physical identity fields are read before and after. A report from a different directory or build digest is refused.

The descriptor can be created from the caller's complete build:

```python
import hashlib, json
from pathlib import Path
cold = Path("/absolute/caller-cold-directory")
cold_report = Path("/absolute/caller-cold-report.json")
def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest()}
spec = {
    "schema": "heptatorch.node12.original2130.products.r40.v1",
    "products": {name: pin(cold / filename) for name, filename in (
        ("image", "heptatorch"), ("runtime", "runtime.hepta"),
        ("manifest", "manifest.json"), ("build", "build.json"))},
    "cold_report": pin(cold_report),
}
descriptor = Path("/absolute/new-products.json")
with descriptor.open("x", encoding="utf-8") as stream:
    stream.write(json.dumps(spec, sort_keys=True, indent=2) + "\n")
print(hashlib.sha256(descriptor.read_bytes()).hexdigest())
```

The entry runs three supervised phases: complete input preparation, exact driver assembly, and the original qualification. Every phase retains its real request, terminal receipt, complete stdout and stderr. Successful completion writes report.json and qualification/report.json under the requested output. The original 2114 tensor-memory/Saved observations must replay byte for byte from their complete saved wire; warning and protocol controls retain their original execution model.

## Bounded evidence

The separately recorded original run passed all 2130 numerical cases and 14 protocol cases, comparing 358756 fields in 2134 native sessions. It observed 194354 frames and 206267 commands. Counts are recomputed from complete current traces. The one existing helper adaptation removes only historical frontend aggregate frame constants; original semantic fields and warning-session counts remain exact. Whole inverse sources and all 23 internal phase records are included under evidence/.

This source assembly is followed by independent public-entry validation. A previous evidence-packaging controller looked for a phase status at the wrong nesting level; the numerical run had already succeeded. The failure is preserved, and corrected packaging reads the complete supervisor receipt.

No numerical tolerance, NaN normalization or signed-zero normalization is applied. No original expected field is dropped or regenerated. These finite cases do not establish a complete PyTorch rewrite; all 17 global gates remain HOLD.

## Independently executed public entry

The public entry completed successfully on fresh products reconstructed by the Node12 end-to-end source chain. Its actual durable job was `1a29f8b812d-d253-cd3b`, exit 0 with complete stdout/stderr EOF (262/0 bytes), and elapsed time 77.818075 seconds. It passed 2130 numerical cases and 14 protocol controls, comparing 358756 fields in 2134 native sessions, 194354 frames and 206267 commands. `reports/public-entry.json` and `reports/public-native-qualification.json` preserve the full reports; `evidence/public-process-records.json` preserves all three outer and 23 inner requests, terminal receipts and complete streams.

Five independent preflight controls passed: optimized Python, wrong INPUTS digest, wrong products descriptor digest, an existing output directory, and a cold-report/build digest mismatch. They all refused before a native numerical run and before creating the requested output. Complete controls and original streams are retained. The preceding guard setup failed because the historical cold executable was absent; that failure remains under `evidence/MISSING_ORIGINAL_COLD_ATTEMPT.json`. No missing historical path was repopulated.

The successful run used the caller's new build.json (65614 bytes, SHA256 `a784dd29a65c411ff01e521484adf7011be171293623f01052187baf74131e38`) and full cold report (35700 bytes, SHA256 `d3819545e3b688cce94379a16f32ca43ff8363638fcff87b8e087bb872e7de4a`). The fixed three native identities and 13 frontend modules were unchanged. This public entry verifies and uses a completed cold build; the separate end-to-end entry performs the source reconstruction and compilation.
