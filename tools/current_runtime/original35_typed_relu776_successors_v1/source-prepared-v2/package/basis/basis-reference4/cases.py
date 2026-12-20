"""Four exact original Wide405 F64 unary slots, with no computed expected values."""
import hashlib,json
CASES=tuple(dict(name="wide-neg-404-unary-"+str(op),group="wide_neg",original_case_index=404,
    original_case_name="successor-unsupported-F64-neg",native_dtype=4,operation=operation,
    input=dict(native_dtype=4,shape=[2],requires_grad=False,raw_hex="000000000000f03f0000000000000080"),
    original_request=dict(opcode=3,operation=op,reserved=[0,0,0,0,0]),
    original_expected_status=7)for op,operation in((12,"exp"),(13,"log"),(14,"sigmoid"),(15,"tanh")))
CASE_SHA256=hashlib.sha256((json.dumps(CASES,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()
LOCATOR="build/original35-wide-unary-reference4.json"
