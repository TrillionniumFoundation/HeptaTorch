"""Two new reference observations for exact original Half factory controls."""
import hashlib
import json
CASES = (
    dict(name="half-neg-369-requires-grad-factory", group="half_neg", original_case_index=369,
         original_case_name="successor-unsupported-half5-neg", native_dtype=5,
         factory=dict(native_dtype=5, shape=[2], requires_grad=True, raw_hex="003c0080"),
         original_request=dict(opcode=97, rank=1, requires_grad=1, shape=[2],
                               reserved=[0,0,0], raw_offset=160, raw_bytes=4),
         original_expected_status=5),
    dict(name="half-neg-370-requires-grad-factory", group="half_neg", original_case_index=370,
         original_case_name="successor-unsupported-half6-neg", native_dtype=6,
         factory=dict(native_dtype=6, shape=[2], requires_grad=True, raw_hex="803f0080"),
         original_request=dict(opcode=97, rank=1, requires_grad=1, shape=[2],
                               reserved=[0,0,0], raw_offset=160, raw_bytes=4),
         original_expected_status=5),
)
CASE_SHA256 = hashlib.sha256((json.dumps(CASES,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()
LOCATOR = "build/original35-half-grad-factory-reference2.json"
