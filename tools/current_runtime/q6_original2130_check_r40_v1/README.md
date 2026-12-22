# Original 2130 numerical cases and 14 protocol controls on q6 v2

This entry runs the complete previously frozen populations against explicitly supplied HIA products. It uses the fixed q6 v2 image, aggregate source, manifest, and all 13 bundled Python frontend modules. It does not compile a replacement image or execute PyTorch.

The matching source-only transformation is in `../physical_metadata_query6_r40_v1/`. Its source transformation and this numerical checker have separate reports and execution identities. All 17 global full-rewrite gates remain HOLD.

## Fixed scope

| Group | Original cases | Strict compared fields |
| --- | ---: | ---: |
| Memory format / contiguous | 2080 | 350235 |
| Saved/in-place regression | 34 | 6182 |
| Gradient-layout warning | 16 | 2339 |
| Declared 60133 protocol controls | 14 | Separate protocol assertions |

The numerical population is exactly 2130 cases and 358756 fields. There are 2134 native sessions because the warning cases include 19 sessions in 16 fresh Python processes. The 2080 and 34 populations are additionally replayed from their complete saved request/response frames, and their entire observations must match byte for byte. All released handles and full native object audits remain checked.

Reference values, case plans, observers, native runners, and the protocol probe are the original complete byte strings. The original protocol probe has only the previously proven explicit path/argument relocation. Warning workers have the same explicit relocation with complete inverse proofs. No case, expected field, error comparison, signed zero, NaN behavior, or tolerance is removed or relaxed.

The historical aggregate frame/command totals belonged to the former frontend. The new frontend emits real diagnostic queries and a different transport grouping. This checker independently decodes every current trace, requires the native and saved-replay counts to agree exactly, and reports those actual counts. The original historical counts remain visible in the report. The only literal change to the complete original finite helper removes its warning16 historical frame/command constants; 2339 warning fields and 19 warning native sessions remain exact.

## Required native products

The image is 14925824 bytes, SHA256 `f7c9234554daef2cc5254f3a6743e428685323b44049d10adaf27cd6c8ad9b92`.
The aggregate source is 13001343 bytes, SHA256 `5fd64d922afe5b6b44b89f807c0db58775a10636cf070e5d14561385d660906f`.
The manifest is 9207 bytes, SHA256 `0070dad703913841736e095b6b7c7143443fa8e435f41f87b6b893184861e505`.

Supply a complete cold build with 41 objects, 42 successful compiler/linker processes, all original 14 capacities, and the complete cold report. The checker reads and verifies all 45 whole products and all build inputs. Its explicit product descriptor has this shape; every path is absolute and every bytes/SHA pair describes the entire current file:

```json
{
  "schema": "heptatorch.q6v2.original2130.products.r40.v1",
  "products": {
    "image": {"path": "/ABS/cold1/heptatorch", "bytes": 14925824, "sha256": "f7c9234554daef2cc5254f3a6743e428685323b44049d10adaf27cd6c8ad9b92"},
    "runtime": {"path": "/ABS/cold1/runtime.hepta", "bytes": 13001343, "sha256": "5fd64d922afe5b6b44b89f807c0db58775a10636cf070e5d14561385d660906f"},
    "manifest": {"path": "/ABS/cold1/manifest.json", "bytes": 9207, "sha256": "0070dad703913841736e095b6b7c7143443fa8e435f41f87b6b893184861e505"},
    "build": {"path": "/ABS/cold1/build.json", "bytes": 0, "sha256": "REPLACE_WITH_COMPLETE_BUILD_SHA256"}
  },
  "cold_report": {"path": "/ABS/report.json", "bytes": 0, "sha256": "REPLACE_WITH_COMPLETE_COLD_REPORT_SHA256"}
}
```

The zeros and replacement strings above are placeholders, not accepted pins. Build/report bytes can differ across a fresh build location because they record exact paths. Image, runtime, manifest, frontend, frozen references, and the 14 capacities stay fixed.

From the repository, with a new output directory outside it:

```sh
python3 -I -S -B tools/current_runtime/q6_original2130_check_r40_v1/run.py \
  --products /ABS/products.json --products-sha256 PRODUCTS_SHA256 \
  --inputs-sha256 INPUTS_SHA256 --output /ABS/new-check
```

Use the complete SHA256 of this directory's INPUTS.json. The executable resource closure includes the original finite assets and fixed supervisor in their existing repository namespaces; it is enumerated explicitly in INPUTS.json. No historical private path is required.

The entry preserves the exact previously qualified native driver, source assembler, and preparation code. It creates a new workspace, verifies complete source inverses for the relocation/count adapter, and invokes the unchanged native driver. All phases use the fixed descendant supervisor. Requests, complete stdout/stderr, terminal receipts, copied input identities, and all observation/trace files are retained. The report explicitly says that the separately completed cold build is reused.

## Evidence and limitations

The first explicitly rebound execution completed all 2130 numerical cases and 14 controls in 76.9341148743406 seconds, with 194354 native frames and 206267 commands. Its full original report is in reports/private-native-qualification.json. This evidence belongs to the exact q6 v2 image and the 13 modules in CLIENT_INPUTS.json. The independently executed public entry has its own report and identity.

The frozen reference has bounded original capture provenance. This entry neither re-runs an oracle nor upgrades the reference to a production-oracle claim. Passing this finite set does not establish complete PyTorch coverage or promote any default runtime.
