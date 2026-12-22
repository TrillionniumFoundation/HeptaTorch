# Materialize the complete qualified 13-module client

This package creates the exact client already qualified with native image 310f6d8e9404f81e53caf2fe49048891b945c9b561c5cc253a94877ec5de4968. It reads the pinned 12 Python modules from main commit 56698ddd2460bfbd354447dd40f28e7a3ec722d3 and writes a fresh client directory, together with all 12 complete preimages for inversion. Every output byte must match the existing qualified 13-module identity.

    python3 -I -S -B apply_qualified_client.py --main-root CHECKOUT/bindings/python/heptatorch --output /new/path/qualified-client

The binding directory is /new/path/qualified-client/client/heptatorch. The tool refuses an existing output and rejects any mismatch in the 12 input module hashes. Newer checkout commits can be used only if these 12 module files remain byte-identical. It does not write the checkout, Git refs, Makefile, root README or default binding selection.

Apply all modules together. Four existing files change: __init__.py, _native.py, _tensor.py and _functional.py. The new _grad_mode.py supplies their shared gradient-mode API. The other eight modules are copied exactly. The SiLU functional edit alone is insufficient because the default Tensor client does not contain the complete qualified mutation/resize/grad implementation. module-map.json lists all 12 input and 13 output byte/SHA256/Git identities and the dependency edges. client-merge.json pins the exact four full forward/inverse patches and the complete added module.

The external ELU/CELU/GELU additions and current nn.py checkpoint/hook additions are retained byte-for-byte. nn.py already equals the qualified version. The entire newer _functional.py differs from the qualified file only at the one SiLU in-place branch; its other bytes are preserved. Every one of the final 13 modules equals the existing qualified source, and source-audit-report.json records all 37 complete three-way originals and inverses.

This materialization is only for an explicitly selected qualified client and compatible native runtime. The main12/800 default remains unchanged. It does not establish numerical qualification for a different native image. All 17 global gates remain HOLD/open, and no native or Torch process is launched by the tool.
