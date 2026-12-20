# Exact single-driver data extraction

The original single-member driver is unchanged. This helper copies only owned capture records and omits their known callable interface slots. It does not traverse or filter original SDK values or state values.

Retain the driver object in the same cell. Capture primary presence and its exact value before calling getLastInvocationCapture or any renderer:

```js
const primary = {
  return_present: false, throw_present: false,
  complete_original_return: undefined, complete_original_throw: undefined
};
let snapshot, snapshotThrow = { present: false, value: undefined };
try {
  primary.complete_original_return = await fn.run(expectedRef);
  primary.return_present = true;
} catch (value) {
  primary.complete_original_throw = value;
  primary.throw_present = true;
}
try { snapshot = fn.getLastInvocationCapture(); }
catch (value) { snapshotThrow = { present: true, value }; }
```

On success, primary.complete_original_return.complete_final_capture.raw is the driver's authoritative returned tail. Its exact identity is complete_final_capture.pin. The complete original returned result is also retained in primary. The tail has not been remotely persisted merely by returning it.

If snapshot was obtained, construct one createTensor188DriverDataExtractor({U,UTF8,Git,C,Capture}) using the fixed Root descriptor-only Capture and invoke extractor.render(primary, snapshot). The result contains complete_capture_raw and complete_capture_identity. Root can store that exact typed packet. The pure extractor.extract(primary, snapshot) is also available for inspection.

The exact omissions are the top-level retained_original_member, phase-local capture_instance slots, the evidence capture's capture_instance, and each boundary capture_attempts entry's instance. Each omitted path is explicitly listed. Original tool requests, return/throw values, state values, phase packets, complete phase raw captures, boundary typed portable snapshots, IO audit, primary values and secondary failures remain in the data packet. Unsupported SDK functions are deliberately not removed: typed rendering rejects them while retaining the original.

If extraction or rendering throws, keep the same extractor object. extractor.getLastExtraction() preserves the exact primary and original snapshot before normalization, the constructed data packet if available, the portable snapshot if available, and the separate encoding exception. This local object itself contains the capture instance and original callable interfaces, so it is not a plain-JSON storage packet. Persist already produced portable evidence as partial evidence, and do not label a rejected full capture as complete. Never rerun the driver because a recorder failed.

The helper invokes no original member, payload, tool, state operation, GO/START or ref change. The 27 new NON_NATIVE assertions concern extraction only. They do not repeat or replace the earlier 202 orchestration assertions.
