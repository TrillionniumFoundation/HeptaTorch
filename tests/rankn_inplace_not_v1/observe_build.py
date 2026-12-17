"""Execute the complete nine-cold-build admission without Torch or native tests."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_observe_build_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    binding = c.load(HERE / "binding.py", "inplace_observe_complete_binding")
    binding.arguments(parser)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,
           "isolated whole-artifact reader with all assertions")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    try:
        result = binding.bind(args)
        c.save(output / "report.json", result)
        terminal = dict(status="PASS_COMPLETE_ACTUAL_NINE_COLD_BUILD_ADMISSION",
            complete_proof=dict(path=str(output / "report.json"), **c.identity(output / "report.json")),
            functions=result["functions"], units=result["units"], processes=result["processes"],
            total_actual_cold_builds=result["total_actual_cold_builds"],
            source_sha256=result["source_sha256"], native_sha256=result["native_sha256"],
            actual_Torch_executed=False, runtime_executed=False,
            numerical_qualification_transferred=False)
        c.save(output / "terminal.json", terminal)
        print(json.dumps(terminal, sort_keys=True), flush=True)
    except BaseException:
        c.save(output / "failure.json", dict(status="FAIL_COMPLETE_BUILD_ADMISSION_RETAINED",
                                            traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
