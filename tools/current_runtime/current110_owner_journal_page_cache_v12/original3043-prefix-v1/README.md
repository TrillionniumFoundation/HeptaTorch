# v12 complete original-prefix diagnostic

The independent v12 Owner descriptor-page cache image was executed once with
the same original selection and limits as the immediately preceding v10
baseline. The actual run completed with exit0 in 29.788972811 seconds and
17.400563 seconds of child CPU; the baseline records 44.121551696 and
24.458742 seconds respectively. This comparison retains scheduling outliers
and does not establish a full3043 performance guarantee.

The actual reader verified all 11,812 selected original frames, 140 complete
Owner observations and 24 original boundary controls. All 12,220 actual
request, response and frame-event records are byte-identical to the recorded
v10 execution. The prefix finishes at `next_node=425` (424 descriptors), not
the full archived batch watermark of 3,887.

The v12 image is 16,777,216 bytes with SHA256
`bc824faca1e8792e3761e384e2605847bbd532602f2bfc9f035798f2d7c3e423`.
The unchanged 60-second CPU limit, 90-second wall alarm and 4 GiB address-space
limit apply to the bounded diagnostic. No completed diagnostic was rerun for
this delivery.

`complete-actual/v12-candidate.envelope.json` and its complete parts retain
all ten actual output files, including the native image, full raw streams,
terminal metadata, boundary report and Owner snapshot. The original baseline
archive is shared from `current110_souget_fixed8_v1/complete-actual/`; its
identity appears in the complete comparison and delivery ledger.

This v12 image is independent of the fixed-eight `so_uget` image. Combining
them would require a new exact source relation, actual native build and
complete original acceptance gates. SOURCE, fresh65 and full3043 admission
are not conferred by this finite diagnostic.
