"""Execute fixed main3870 source, qualified streamed-tool binding, both cold runtime builds and custody."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "a33d353461c11f656bd1794ff501b03095eca2296788d35a1b2f02c3046524d9":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse
import traceback


def execute(phase, root, base, upstream, contract):
    output = root / {"source": "admission", "linker-source": "linker-source",
                     "linker-bind": "linker-bind", "cold": "cold", "custody": "custody"}[phase]
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.public32.original-native-stage.v1", phase=phase,
                  status="IN_PROGRESS", supervised_processes=[], application_executed=False,
                  Torch_executed=False, runtime_qualified=False,
                  full_pytorch_rewrite_complete=False, qualification="HOLD")
    save(output / "result.json", report)
    inputs = None
    try:
        inputs = common.bind_inputs(base, contract)
        source = inputs.module(HERE / "source.py", "public32_stage_literal_source",
                               contract["local_inputs"]["source.py"])
        if phase == "source":
            report = source.admit(output, base, contract)
        elif phase in ("linker-source", "linker-bind"):
            linker_module = inputs.module(HERE / "linker.py", "main3870_stage_streamed_linker",
                                          contract["local_inputs"]["linker.py"])
            operation = linker_module.admit if phase == "linker-source" else linker_module.bind
            report = operation(output, root, base, upstream, contract)
        elif phase == "cold":
            cold = inputs.module(HERE / "cold.py", "public32_stage_original_double_cold",
                                 contract["local_inputs"]["cold.py"])
            compiler = root / "streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler"
            linkers = {side: root / "streamed-linker" / ("cold-" + side) / "generator-session-linker-object-stream"
                       for side in ("a", "b")}
            report = cold.execute(output, base, upstream, contract, compiler, linkers, report)
        elif phase == "custody":
            custody_module = inputs.module(HERE / "custody.py", "main3870_actual_attempted_input_custody",
                                           contract["local_inputs"]["custody.py"])
            report = custody_module.execute(output, root, base, contract, report)
        else:
            raise ValueError("unknown exact native phase")
        report["complete_fixed_inputs"] = inputs.finish()
        report["all_fixed_inputs_unchanged"] = True
        return report
    except BaseException as error:
        report.update(status="FAIL_MAIN3870_STREAMED_LINKER_" + phase.upper() + "_STAGE",
                      execution_error=dict(type=type(error).__name__, message=str(error)))
        common.write_new(output / "failure.txt", traceback.format_exc().encode())
        raise
    finally:
        save(output / "result.json", report)


def main():
    common.environment()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("source", "linker-source", "linker-bind", "cold", "custody"), required=True)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    base, root, upstream = args.base.absolute(), args.root.absolute(), args.upstream.absolute()
    need(base.resolve(strict=True) == base and root.resolve(strict=True) == root
         and upstream.resolve(strict=True) == upstream,
         "canonical existing original native baseline and evidence root")
    result = execute(args.phase, root, base, upstream, decode(read(HERE / "contract.json")[0]))
    print(common.canonical({key: result.get(key) for key in
        ("status", "phase", "candidate", "source", "application_executed",
         "Torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete")}), flush=True)


if __name__ == "__main__":
    main()
