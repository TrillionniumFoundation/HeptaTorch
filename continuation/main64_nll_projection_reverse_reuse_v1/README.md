# NLL projection: reuse complete inverse bytes within one call

This is a source-only candidate for the fixed 649c NLL projection. It is not installed in PNLL, Batch, M/Q, the Outer workflow, or the active CI chain.

## Confirmed repeated work

`project_components` currently reverses each of the same three changed units and the complete runtime twice. The first pass checks every complete inverse against the original bytes. The second pass repeats the same reverse operations only to populate the final inverse mapping. The relevant bytes and operation lists are not modified between those points.

The four chain input buffers total 16,457,605 B. Their verified inverse results total 16,380,914 B. These are complete logical buffer lengths, not measured bytes scanned, I/O, allocations, RSS, elapsed time, or predicted speedup. The detailed analysis records every intermediate length.

On the successful fixed Batch run path, the last stage invokes this NLL projection four times. The independent Batch read invokes it once. Complete parent reads remain required and are not removed. M's additional client-domain reads happen after the Batch CLI phases and are not charged here as an internal Batch hotspot.

## Exact two-region change

The first inverse pass keeps its original uniqueness and equality checks, then saves each successful immutable unit result in a function-local dictionary. The successful runtime inverse is held in a local bytes variable. The later inverse mapping uses these values. The complete final `inverse == before` check, manifest inverse, current14/SOURCE13 gates, physical reads and all caller checks remain.

The original `need`, `one`, `client_literals`, and nested `reverse` bodies are unchanged. Only two complete text regions inside `project_components` differ; the full forward and inverse are recorded in the derivation. No cross-call cache, report cache, or cached validation result is added.

## Resource boundary

Keeping the successful first results extends their lifetime until later inverse-map assembly in the same call. The fixed immutable result payload is 16,380,914 B, excluding Python overhead. This is not a peak-RSS bound. No wall-clock claim is made and the 600-second cap remains unchanged.

## Binding remains explicit and pending

A future successor would need new projection, PNLL P/I/D/READY, Batch/BI, OI/M/Q, Outer/PF/W and YAML identity propagation. No source82, current14, manifest, CLIENT_INPUTS, SOURCE census, O52 map, cases, dtype, protocol, memory family, or native qualification changes are claimed. The existing 649c/b651/c017/0bb chain is untouched.

Only direct source text and metadata checks were performed. No Python, SOURCE, native, fixtures, author/CLOSED entries, Actions, logs, artifacts, refs, or workflows were executed or modified.
