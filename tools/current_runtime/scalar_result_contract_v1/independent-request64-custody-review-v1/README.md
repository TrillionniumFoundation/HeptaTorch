# Independent static review of exact request64 custody recovery

The complete fixed recovery controller, 252-file manifest, actual active builder, unchanged machine inspector and both source profiles were whole-read. The actual independent V8 review passed in 363 ms. No Python recovery, H process or native tool was executed by this review.

The original request uses the 36-byte HIACGS01 header with exactly 64 objects, four-byte entry name `step`, and zero flags. Each of the 64 length words, whole object bytes and original per-object SHA is checked; full re-encoding must reproduce the entire request with no pending or trailing byte. Both original 64-unit sources are checked under the same 14 limits. Source and object order is compared with the pinned original build, all other 63 source bodies stay byte-identical, and unit27 is tied to its full prior before/after source and object pair.

Replacing the 995,848-byte object with the fixed 997,616-byte object adds exactly 1,768 bytes: 20,700,500 becomes 20,702,268. Both original object and request ceilings remain satisfied. All 64 before/after machine views, both whole stacks, the 41,011-byte binding file and successor request are constrained by exact historical full-byte hashes. This review checks the source obligations and pinned relations; it does not claim those 64 ELF bodies were itself read or reconstructed.

The controller loads the unchanged builder under a non-main run name and calls only source-checking functions. The builder's subprocess launcher is nested under its uncalled main. The complete inspector has only standard-library imports and the original inspect/longest functions. No compiler, linker or executable image is launched or recovered. Historical process records and file versions remain historical; fresh physical reads are reported separately. The 60-second CPU, 90-second alarm and 1 GiB address-space reader budgets do not supply aggregate-cgroup or runtime qualification.

The fixed inspector retains Python assertions. Use the intended assertions-enabled isolated interpreter; this source review does not broaden the fixed controller to arbitrary Python execution modes. Exact input and historical output identities remain enforced by explicit need checks.

The first independent review attempt failed an erroneous reviewer assumption that the original check_sources span exceeded 5,000 bytes. Its exact complete span is 4,073 bytes. The original failed checker, actual failure and full inverse fixing that review-only size assumption are retained; the recovery controller was not changed.
