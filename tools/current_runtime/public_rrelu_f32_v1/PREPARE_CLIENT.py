"""Create an isolated RReLU client from the complete published e157 client."""
import argparse
import ast
import hashlib
import json
from pathlib import Path


def pin(data):
    return {
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob_sha": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest(),
    }


MODULE_APPEND = '''

class RReLU(Module):
    """Randomized leaky ReLU evaluated by the native HIA kernel."""

    __constants__ = ["lower", "upper", "inplace"]

    def __init__(self, lower=1.0 / 8, upper=1.0 / 3, inplace=False):
        super().__init__()
        self.lower = lower
        self.upper = upper
        self.inplace = inplace

    def forward(self, input):
        return functional.rrelu(
            input, self.lower, self.upper, self.training, self.inplace)

    def extra_repr(self):
        inplace_str = ", inplace=True" if self.inplace else ""
        return f"lower={self.lower}, upper={self.upper}{inplace_str}"


__all__.append("RReLU")
'''
FUNCTIONAL_APPEND = '\n\nfrom ._activation_rrelu import rrelu\n'


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--installed", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest_raw = args.manifest.read_bytes()
    assert pin(manifest_raw)["sha256"] == "0b7008ceb498498e69c52e6db9bd22183449fc6dcca660677b814272d57e68fb"
    manifest = json.loads(manifest_raw)
    client = [item for item in manifest["files"] if item["path"].startswith("client/")]
    assert len(client) == 14
    inputs = {}
    for item in client:
        data = (args.installed / item["path"]).read_bytes()
        assert pin(data) == {key: item[key] for key in pin(data)}
        inputs[item["path"]] = data
    assert b"def rrelu(" not in inputs["client/heptatorch/_functional.py"]
    assert b"class RReLU(" not in inputs["client/heptatorch/nn.py"]
    args.output.mkdir(parents=True, exist_ok=False)
    records = []
    for name, original in inputs.items():
        suffix = (FUNCTIONAL_APPEND if name.endswith("/_functional.py") else
                  MODULE_APPEND if name.endswith("/nn.py") else "").encode()
        updated = original + suffix
        ast.parse(updated)
        path = args.output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(updated)
        records.append({"path": name, "before": pin(original), "after": pin(updated),
                        "appended_utf8": suffix.decode(), "all_original_bytes_unchanged": True})
    new = Path(__file__).with_name("_activation_rrelu.py").read_bytes()
    ast.parse(new)
    (args.output / "client/heptatorch/_activation_rrelu.py").write_bytes(new)
    report = {
        "schema": "heptatorch.rrelu.public-client-candidate.v1",
        "status": "PASS_PREPARED_SOURCE_ONLY",
        "source_runtime_sha256": "e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719",
        "image_sha256": "186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6",
        "complete_parent_client_files": 14, "complete_candidate_client_files": 15,
        "parent_manifest": pin(manifest_raw), "relations": records,
        "new_module": pin(new), "kernel_opcode": 65560,
        "HIA_changed": False, "numerical_or_native_execution": False,
        "public_grad_fn_classification": "PENDING_NATIVE_TAG52",
        "inplace_support": False, "all_dtype_and_rank_support": False,
    }
    (args.output / "PREPARATION_REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "client_files": 15, "changed_parent_files": 2}))


if __name__ == "__main__":
    main()
