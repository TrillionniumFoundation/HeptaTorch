import tempfile,types
receiver_path=root/"tools/main3870_actual48_8_archive_receipt_v1/receive.py"
receiver_raw=receiver_path.read_bytes()
assert {"bytes":len(receiver_raw),"sha256":hashlib.sha256(receiver_raw).hexdigest()}==pins["tools/main3870_actual48_8_archive_receipt_v1/receive.py"]
module=types.ModuleType("main3870_workflow_output_regression")
module.__file__=str(receiver_path)
exec(compile(receiver_raw,str(receiver_path),"exec",dont_inherit=True,optimize=0),module.__dict__)
previous_output=os.environ.get("GITHUB_OUTPUT")
positive={
    "plan_sha256":"0"*64,
    "plan_bytes":123,
    "windows":"[0,1]",
    "handoff_id":"17315004788",
    "handoff_sha256":"1"*64,
    "handoff_bytes":456,
}
bad_names=["","1plan","Plan_sha256","plan-hash","plan.hash","plan=hash","plan\nhash","plan\rhash"]
bad_values=["line1\nline2","line1\rline2"]
try:
    with tempfile.TemporaryDirectory(prefix="main3870-output-contract-") as directory:
        output=Path(directory)/"output"
        output.write_bytes(b"")
        os.environ["GITHUB_OUTPUT"]=str(output)
        module.github_output(positive)
        expected="".join(name+"="+str(value)+"\n" for name,value in positive.items()).encode("utf-8")
        assert output.read_bytes()==expected
        for name in bad_names:
            before=output.read_bytes()
            try:
                module.github_output({name:"value"})
            except AssertionError:
                pass
            else:
                raise AssertionError("invalid output name accepted: "+repr(name))
            assert output.read_bytes()==before
        for value in bad_values:
            before=output.read_bytes()
            try:
                module.github_output({"plan_sha256":value})
            except AssertionError:
                pass
            else:
                raise AssertionError("multiline output value accepted")
            assert output.read_bytes()==before
        print(json.dumps({"status":"PASS_ACTUAL_WORKFLOW_OUTPUT_IDENTIFIER_REGRESSION",
            "complete_output_keys":list(positive),"complete_output_identity":{"bytes":len(expected),"sha256":hashlib.sha256(expected).hexdigest()},
            "invalid_names_refused":len(bad_names),"multiline_values_refused":len(bad_values),
            "whole_output_unchanged_on_refusal":True,"archived_code_executed":False,
            "native_reexecuted":False,"Torch_reexecuted":False},sort_keys=True),flush=True)
finally:
    if previous_output is None:
        os.environ.pop("GITHUB_OUTPUT",None)
    else:
        os.environ["GITHUB_OUTPUT"]=previous_output
