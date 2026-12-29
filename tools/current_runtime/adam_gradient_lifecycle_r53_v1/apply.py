#!/usr/bin/env python3
"""Preserve caller-owned Adam gradients while balancing native query results."""
import argparse
import hashlib
import json
from pathlib import Path


SUPPORTED = {
    "92613d4ebb9dab7d028e9fc4a6d594c20e45bd1f9d556e08dd6d3a4253d2d308": "r51-matching",
    "9f6ee66fe0021d8dd9db31f5b661d41412cc9e75eb7b7399ddc41a966b6031fb": "r52-sgd-matching",
}

OLD_COLLECT = '''                    gradient = parameter.grad
                    if gradient is None:
                        continue
                    try:
                        self._parameter(parameter)
                        values = self.state[parameter]
                        if not values:
                            self._initialize(parameter, group, values)
                        entry = [values["step"], values["exp_avg"], values["exp_avg_sq"]]
                        if group["amsgrad"]:
                            entry.append(values["max_exp_avg_sq"])
                        active.append((parameter, entry))
                    finally:
                        gradient.release()
'''

NEW_COLLECT = '''                    with self._session._gate:
                        if not self._has_gradient(parameter):
                            continue
                        self._parameter(parameter)
                        values = self.state[parameter]
                        if not values:
                            self._initialize(parameter, group, values)
                        entry = [values["step"], values["exp_avg"], values["exp_avg_sq"]]
                        if group["amsgrad"]:
                            entry.append(values["max_exp_avg_sq"])
                        active.append((parameter, entry))
'''

OLD_ZERO = '''    def zero_grad(self, set_to_none=True):
        self._live()
        for group in self.param_groups:
            for parameter in group["params"]:
                gradient = parameter.grad
                if gradient is None:
                    continue
                try:
                    if set_to_none:
                        parameter.grad = None
                    else:
                        gradient.requires_grad_(False)
                        with no_grad():
                            gradient.fill_(0)
                finally:
                    gradient.release()
'''

NEW_ZERO = '''    def zero_grad(self, set_to_none=True):
        self._live()
        for group in self.param_groups:
            for parameter in group["params"]:
                # Native zero_grad detaches a bound gradient in place before
                # zeroing it. No Python gradient wrapper is borrowed/released.
                with self._session._gate:
                    if self._has_gradient(parameter):
                        parameter.zero_grad(set_to_none=bool(set_to_none))
'''

HELPER = '''    def _has_gradient(self, parameter):
        # A gradient query publishes one independent native reference. Only
        # balance that reference; Tensor.grad can return a caller's cached
        # Tensor, whose Python/native lifetime belongs to that caller.
        session = self._session
        row = session.native.command(91, session._handle(parameter))
        if row.payload:
            raise ProtocolError("native Adam gradient query returned a payload")
        if not row.value:
            return False
        session._release_owned_public_reference(row.value, rankn=parameter._rankn)
        return True

'''


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def transform(source):
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
    if digest not in SUPPORTED:
        raise ValueError("unsupported original matching optimizer identity")
    prefix, separator, adam = source.partition("\nclass Adam:\n")
    if not separator or adam.count(OLD_COLLECT) != 1 or adam.count(OLD_ZERO) != 1:
        raise ValueError("expected complete original Adam gradient lifetime paths")
    entry = "    def step(self, closure=None):\n"
    if adam.count(entry) != 1 or "    def _has_gradient(" in adam:
        raise ValueError("expected one original Adam step")
    adam = adam.replace(entry, HELPER + entry, 1)
    adam = adam.replace(OLD_COLLECT, NEW_COLLECT, 1).replace(OLD_ZERO, NEW_ZERO, 1)
    result = prefix + separator + adam
    compile(result, "heptatorch/optim.py", "exec")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, output = args.client_source.resolve(), args.output.absolute()
    if output.exists() or source == output or source in output.parents:
        raise ValueError("output must be fresh and outside the source client")
    paths = sorted((source / "heptatorch").glob("*.py"))
    if len(paths) != 14 or any(not p.is_file() or p.is_symlink() for p in paths):
        raise ValueError("a complete fourteen-file protocol client is required")
    before = {p.name: p.read_bytes() for p in paths}
    successor = transform(before["optim.py"].decode("utf-8")).encode("utf-8")
    (output / "heptatorch").mkdir(parents=True, exist_ok=False)
    for name, raw in before.items():
        (output / "heptatorch" / name).write_bytes(successor if name == "optim.py" else raw)
    if any(p.read_bytes() != before[p.name] for p in paths):
        raise RuntimeError("source client changed during composition")
    after = {name: (output / "heptatorch" / name).read_bytes() for name in before}
    changed = [name for name in before if before[name] != after[name]]
    if changed != ["optim.py"]:
        raise RuntimeError("only the matching optim.py may change")
    report = {
        "schema": "heptatorch.adam-gradient-lifecycle.client.r53.v1",
        "status": "PASS_CLIENT_COMPOSITION_ONLY",
        "source_profile": SUPPORTED[identity(before["optim.py"])["sha256"]],
        "changed_files": changed,
        "before": {name: identity(raw) for name, raw in before.items()},
        "after": {name: identity(raw) for name, raw in after.items()},
        "source_unchanged": True, "native_image_changed": False,
        "tensor_arithmetic": "HIA native commands",
        "runtime_qualified": False, "full_optimizer_contract_qualified": False,
    }
    (output / "COMPOSITION.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "changed_files": changed}, sort_keys=True))


if __name__ == "__main__":
    main()
