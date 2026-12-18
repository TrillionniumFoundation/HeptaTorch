# Complete partition report representation

The original source admission run 6770 failed before native execution. The complete capacity planner returns `boundaries` as Python tuples inside a list. The original production writer serializes the whole report into JSON arrays. Comparing the raw Python report with its stored JSON representation therefore rejected the valid report.

This successor calls that same original `legacy.build.json_bytes` writer on the entire regenerated report, reads the complete result with `json.loads`, and requires the complete writer round-trip to match. It then executes the original complete dictionary equality, every original capacity predicate, all emitted unit byte comparisons, all build products/processes/resources, and the unchanged fixed reference admission. No report field is removed or substituted. The whole old reader and checker are retained and reconstructed by exact full-file inverses.

All 224 cases, original reference, numerical/Owner/public wire observers, original resources and the 34 earlier source rejection controls remain unchanged. Four new complete-source controls reject mutations of the new and preserved reader/checker files. The original FAIL remains evidence. No new native qualification is asserted by this source edit.
