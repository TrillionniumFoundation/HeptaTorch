#!/usr/bin/env python3
"""Copy one complete protocol client and repair native SGD query ownership."""

import argparse
import hashlib
import json
from pathlib import Path


IMPORT = "from ._native import ProtocolError\n"
HELPER_BEFORE = "    def step(self, closure=None):\n"
HELPER = '''    def _has_gradient(self, handle):
        # Opcode 91 publishes one owned native reference even when the caller
        # only needs a presence test. Balance it before scheduling mutations;
        # the parameter's gradient binding independently keeps the Tensor live.
        gradient = self._session.native.command(91, handle)
        if gradient.payload:
            raise ProtocolError("native gradient query returned a payload")
        if not gradient.value:
            return False
        self._session._release_owned_public_reference(gradient.value)
        return True

'''
QUERY = '''                    gradient = self._session.native.command(91, handle)
                    if gradient.payload:
                        raise ProtocolError("native gradient query returned a payload")
                    if gradient.value:
'''
CLOSURE = "            loss = None if closure is None else closure()\n"
CLOSURE_REPLACEMENT = '''            loss = None
            if closure is not None:
                with enable_grad():
                    loss = closure()
'''
CANONICAL_SHA256 = "0c229b6fe2986c72c0f877ad3cdb7dc0e7d4802200b113ef89a83e96b58c1fe9"
MATCHING_SHA256 = "92613d4ebb9dab7d028e9fc4a6d594c20e45bd1f9d556e08dd6d3a4253d2d308"


def transform(source):
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
    if digest == MATCHING_SHA256:
        # The matching client already balances all three SGD gradient query
        # paths and has additional stateful optimizers. Preserve those bodies.
        if source.count(CLOSURE) != 1:
            raise ValueError("expected one original matching SGD closure")
        return source.replace(CLOSURE, CLOSURE_REPLACEMENT)
    if digest != CANONICAL_SHA256:
        raise ValueError("unsupported original optimizer source identity")
    if source.count(IMPORT) != 1 or source.count(HELPER_BEFORE) != 1:
        raise ValueError("expected one native SGD import and step method")
    if source.count(QUERY) != 2 or source.count(CLOSURE) != 1:
        raise ValueError("expected the original two owned gradient queries and closure")
    if "    def _has_gradient(" in source or "from ._grad_mode import enable_grad" in source:
        raise ValueError("SGD lifecycle successor already present")
    source = source.replace(IMPORT, IMPORT + "from ._grad_mode import enable_grad\n")
    source = source.replace(HELPER_BEFORE, HELPER + HELPER_BEFORE)
    source = source.replace(QUERY, "                    if self._has_gradient(handle):\n")
    source = source.replace(CLOSURE, CLOSURE_REPLACEMENT)
    # R51 exposes the current F64 SGD command; canonical still named its
    # retired predecessor. Matching already uses the current native command.
    return source.replace("(60130, 1, handle,", "(61130, 1, handle,")


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = args.client_source.resolve()
    output = args.output.absolute()
    if output.exists() or source == output or source in output.parents:
        raise ValueError("output must be fresh and outside the source client")
    package = source / "heptatorch"
    paths = sorted(package.glob("*.py"))
    if len(paths) != 14 or any(not path.is_file() or path.is_symlink() for path in paths):
        raise ValueError("complete fourteen-file protocol client required")
    before = {path.name: path.read_bytes() for path in paths}
    successor = transform(before["optim.py"].decode("utf-8")).encode("utf-8")
    compile(successor, "heptatorch/optim.py", "exec")
    output.mkdir(parents=True, exist_ok=False)
    (output / "heptatorch").mkdir()
    for name, raw in before.items():
        (output / "heptatorch" / name).write_bytes(successor if name == "optim.py" else raw)
    if any(path.read_bytes() != before[path.name] for path in paths):
        raise RuntimeError("source client changed during composition")
    after = {name: (output / "heptatorch" / name).read_bytes() for name in before}
    changed = [name for name in before if before[name] != after[name]]
    if changed != ["optim.py"]:
        raise RuntimeError("only optim.py may change")
    report = {
        "schema": "heptatorch.sgd-lifecycle-client.r52.v1",
        "status": "PASS_CLIENT_COMPOSITION_ONLY",
        "source": str(source), "output": str(output), "changed_files": changed,
        "before": {name: identity(raw) for name, raw in before.items()},
        "after": {name: identity(raw) for name, raw in after.items()},
        "source_unchanged": True, "native_image_changed": False,
        "runtime_qualified": False, "full_optimizer_contract_qualified": False,
    }
    (output / "COMPOSITION.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "changed_files": changed,
                      "report": str(output / "COMPOSITION.json")}, sort_keys=True))


if __name__ == "__main__":
    main()
