#!/usr/bin/env python3
"""Execute all original Live32 trajectories on the exact joint2350 image."""
import argparse
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/legacy_live32_training_v1/run.py'
ORIGINAL_SHA = '19aef8f35c7421366b50b444f8a971328f9defecc066f54c885a67e53d664af1'


def main():
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument('--build-report', type=Path, required=True)
    parser.add_argument('--checker', type=Path, required=True)
    args, rest = parser.parse_known_args()
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError('complete frozen training2269 adapter source')
    base = types.ModuleType('joint2350_original_live32_adapter')
    base.__file__ = str(ORIGINAL)
    exec(compile(raw, str(ORIGINAL), 'exec', dont_inherit=True, optimize=0), base.__dict__)
    base.read(ORIGINAL, ORIGINAL_SHA)
    edits = [
        ('explicit new image identities and report labels', '2269', '2350', 11),
        ('actual new source compilation units', 'units=41', 'units=42', 1),
        ('actual complete paired product census message',
         'entire129 current build artifacts and complete tools unchanged',
         'entire133 current build artifacts and complete tools unchanged', 1),
        ('new complete same-image build reader arguments and source inverse',
         'binding = module(HERE / "binding.py", binding_raw, "live32_training_binding")',
         'binding = module(HERE / "binding.py", binding_raw, "live32_joint2350_binding",\n'
         '        {"JOINT_ARGUMENTS": JOINT_ARGUMENTS, "JOINT_ADAPTER_PROOF": JOINT_ADAPTER_PROOF,\n'
         '         "JOINT_ADAPTER_INPUTS": JOINT_ADAPTER_INPUTS, "JOINT_ADAPTER_RAW": JOINT_ADAPTER_RAW})', 1),
    ]
    derived, proof = base.derive(raw, edits, ('prepare',))
    proof.update(schema='heptatorch.live32.joint2350.complete-training-adapter-inverse.v1',
        complete_original_source_recovered=True, original_population_modified=False,
        original_native_transport_or_numerical_owner_predicates_modified=False,
        accepted_parent_mode='provided_exact_2330', native_executed=False, Torch_executed=False)
    inputs = {str(ORIGINAL): base.identity(base.read(ORIGINAL, ORIGINAL_SHA)),
              str(Path(__file__).resolve()): base.identity(base.read(Path(__file__).resolve()))}
    executed = base.module(Path(__file__).resolve(), derived, 'joint2350_original_live32_entry',
        dict(JOINT_ARGUMENTS=dict(build_report=str(args.build_report.resolve(strict=True)),
                                 checker=str(args.checker.resolve(strict=True))),
             JOINT_ADAPTER_PROOF=proof, JOINT_ADAPTER_INPUTS=inputs, JOINT_ADAPTER_RAW=raw))
    sys.argv = [str(Path(__file__).resolve())] + rest
    return executed.main()


if __name__ == '__main__':
    raise SystemExit(main())
