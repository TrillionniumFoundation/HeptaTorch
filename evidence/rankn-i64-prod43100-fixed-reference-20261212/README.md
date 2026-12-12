# Frozen I64 prod reference before native implementation

All 14 complete fixed-reference source files are published with their immutable source contract. The 43,100 inputs were fixed before observation and before the new HIA prod implementation. They cover 1,492 rank0..64 geometries, six layouts, valid/invalid signed axes, both keepdim flags, empty tensors, signed-I64 limits, zeros and multiplication overflow patterns. High ranks use representative axes; ranks through8 cover every axis and negative equivalent.

Actual fixed-wheel job 1a269846c1b-10ced-da96 recorded 29,672 successes and 13,428 exceptions. All original11 provenance checks and all12,567 installed distribution files passed before and after observation. The wheel is 2.15.0+cpu at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; frozen inventory target is31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457.

An independent isolated reader consumed all128,575,472 observation bytes and all43,100 ordered rows, checking input invariance and complete output metadata. Every successful result had version0, including425 whole-empty reductions and1,424 selected-empty-axis reductions with nonempty output. Exceptions comprise11,936 IndexError and1,492 TypeError from the invalid whole-tensor keepdim overload. No native product was executed by this census.

Original census launch db8a returned launch_unknown and was formally fenced as retired_unobserved. Its original receipt and unknown history remain preserved; unchanged source ran under a new durable identity dbc9 and fresh output directory. No unknown result is counted as a pass.

The complete observation stream and1,954,256-byte premeasurement file are pinned by the reports/contracts and remain on the execution host; they are not claimed as fully packaged in this increment. These are reference results only. HIA prod implementation, native comparison and independent replay are separate gates. Full upstream closure remains0/2590 schemas,0/688 derivatives,0/17 systems.
