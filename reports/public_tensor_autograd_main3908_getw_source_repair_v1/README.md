# main3908 Autograd getw exported-provider source repair

## Original actual failure

Run 50575879140, job 156058074694, source 09dd262bf2e7c52c9fb3df3b7fc08a27fa782ffb passed the 41 whole source pins and then failed in source_lineage.py with KeyError: 'getw'. The complete original failure remains published at fed2ee4b3ef2f50a652dce0670a26a3208fe5b22. Later native and reference execution was skipped. This package does not reclassify that run.

Both the original 204 selected interfaces and the current 221 selected interfaces omit getw. The failed check incorrectly treated those finite selected maps as the full program symbol table. The original complete 63-unit plan and current complete 64-unit plan each export getw from ordinal 5; the separate private RNG definition is not this provider.

## Concrete repair

The two complete provider units were read and verified. The original unit is 211450 bytes / e92162adfc35ec8d2440d44259186a9bf4f97cf9c50853eabd1ec9665668a521. The current unit is 193639 bytes / 6e1ce609476dc7721d4bd8c29e65314b065d5721db3573562d87d2d47007d907. Their entire getw definitions are identical: 809 bytes / ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a, at original byte offsets 3427 and 5418.

The new pinned getw-provider-sources.json retains the complete original plan and original unit. The existing bundled current plan identifies the current provider, and source_lineage reads the entire current unit from the existing fixed native checkout. It verifies the full plan/manifest/storage association, unique exported provider, all unit definition names in order, exact byte offset, whole body, typed header and direct call. The actual current physical readback is added to the existing seven-field input custody and final recheck.

check.py passes its existing native checkout, already verified current plan, and input map. The original 21-file derivation appends this one exact call edit and retains every original parent and earlier edit. No getw row is invented in either selected map. The 204/221 interfaces, 172 whole equal bodies, 31 forwarded bodies, all 326 exact call-site substitutions, 13 forwarders, four fallback wrappers, Owner and historical canonical matmul route remain in their original scope. This does not claim a new transitive HIA closure.

Five existing production files change and two source-only files are added. The original Runtime, Tensor class, HIA, numerical cases, original reference, physical lifetime predicates, limits and workflow step order are unchanged.

## Actual-source CPython regression, pending CI

Within the existing source step, the pinned workflow invokes getw_source_controls.py with isolated unoptimized CPython 3.12 before the original complete check.py. It uses the actual complete source inputs and executes the actual repaired bind function.

The eleven planned outcomes comprise the original missing-key reproduction, complete repaired-source acceptance, and nine refusals: wrong body offset; changed body despite a recomputed whole-unit identity; changed result ABI; CRLF conversion; a second exported RNG provider; changed storage identity; changed whole-plan pin; changed original source identity; and removal of one original forwarding site, leaving 325.

Each refusal requires the precise ValueError branch and preserves the full traceback. Both overall success and failure preserve complete source reports. No HIA, Tensor or Torch computation is performed by these controls. Their real CPython execution is still pending CI.

## Reproducibility and retained reader failures

generate.js derives all seven complete production files and eight exact existing-file edits from fourteen complete immutable originals. source-review.js separately checks the complete API, provider source, original failure, contract, workflow and inverse boundaries. The fresh replay reads 31 complete immutable blobs, reconstructs all seven files byte for byte, and compares both complete original reports.

The completed hosted SOURCE counts are 191 generation checks, 362 independent source checks and 143 fresh replay checks. They are SOURCE results, not CPython or native results. The fresh replay result is 27767 bytes / df8b2faedc996b4b4717f008fbaec53ba9fa3864897549eebcff79e10c006236.

The reviewer initially compared map insertion order rather than map value equality; its full failure and one exact correction are retained. The fresh loader initially omitted the final UTF8 factory invocation; the original two-input failure and exact two-character correction are retained. Neither affected production. The final loader and all seven production bodies were then freshly read from Git and replayed completely.

The Ready gives the only replay module, input packet, expected full result and production roster. All publication is left to Root. No branch ref, workflow dispatch, native process, archived program, original log fetch or application payload decoder was invoked here.
