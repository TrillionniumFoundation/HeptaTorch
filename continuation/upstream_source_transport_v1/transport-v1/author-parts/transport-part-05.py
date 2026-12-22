
def capture(args):
    root, inputs, complete, facts = load_inputs(args.repository, args.input_sha256)
    output, evidence = args.output.absolute(), args.transport_output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh original capture directory")
    need(evidence.resolve() == evidence and not evidence.exists(), "fresh transport process directory")
    need(output != evidence and output not in evidence.parents and evidence not in output.parents,
         "transport records remain outside the original capture directory")
    evidence.mkdir(parents=True)
    process = evidence / "process"
    process.mkdir()
    argv = [sys.executable, "-I", "-S", "-B", str(root / inputs["transport_program"]["path"]),
            "--worker", "--repository", str(root), "--input-sha256", args.input_sha256,
            "--entry", args.entry, "--output", str(output), "--transport-output", str(evidence)]
    intent = dict(argv=argv, cwd=str(root), timeout_seconds=900,
                  environment=dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8"))
    write_new(process / "intent.json", encode(intent))
    supervisor = load_module(root, inputs["original_supervisor"],
                             complete[inputs["original_supervisor"]["path"]],
                             "fixed_upstream_original_supervisor")
    report = dict(schema="heptatorch.fixed-upstream.transport-capture.v1", status="FAIL",
        original_supervisor=inputs["original_supervisor"],
        actual_original_supervisor_timeout_seconds=900, entry=args.entry,
        complete_input_identity=identity(whole(root / INPUT_PATH)[0]),
        original_inputs_before=facts, original_programs_modified=False,
        original_content_predicates_modified=False, whole_original_failure_preserved=True,
        complete_primary=None, retention_errors=[], numerical_qualification=False,
        native_executed=False, Torch_executed=False)
    primary = None
    returned = None
    try:
        returned = supervisor.execute(argv, process, 900, cwd=root, mirror_stderr=True)
    except BaseException as error:
        primary = error
        report["complete_primary"] = error_value(error)
    finally:
        retained = {}
        for relative in ("process/intent.json", "process/runner.json",
                         "process/runner.stdout", "process/runner.stderr", "worker/report.json"):
            try:
                raw, fact = whole(evidence / relative)
                retained[relative] = raw
                report.setdefault("complete_files", {})[relative] = fact
                if relative.endswith(".json"):
                    report.setdefault("complete_original_JSON", {})[relative] = json.loads(raw)
            except BaseException as error:
                report["retention_errors"].append(dict(path=relative, error=error_value(error)))
        try:
            report["original_inputs_after"] = recheck_inputs(root, facts)
        except BaseException as error:
            report["retention_errors"].append(dict(role="input-recheck", error=error_value(error)))
        if primary is None:
            try:
                need(not report["retention_errors"], "all original process files retained")
                receipt = json.loads(retained["process/runner.json"])
                child = json.loads(retained["worker/report.json"])
                need(receipt == returned and json.loads(retained["process/intent.json"]) == intent,
                     "whole original returned runner and actual saved intent")
                need(receipt["argv"] == argv and receipt["timeout_seconds"] == 900
                     and receipt["started"] and receipt["exit_code"] == 0
                     and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                     and not receipt["forced_cleanup"] and not receipt.get("timed_out", False)
                     and not receipt.get("execution_error")
                     and receipt["cleanup_errors"] == []
                     and receipt["running_descendants_after_cleanup"] == [],
                     "complete original supervisor verdict and strict process-tree cleanup")
                for name in ("stdout", "stderr"):
                    raw = retained["process/runner." + name]
                    need(len(raw) == receipt[name + "_bytes"]
                         and hashlib.sha256(raw).hexdigest() == receipt[name + "_sha256"],
                         "whole original process stream identity")
                need(retained["process/runner.stderr"] == b"", "successful original capture has no stderr")
                need(child["schema"] == "heptatorch.fixed-upstream.transport-worker.v1"
                     and child["status"] == "PASS_BOUNDED_TRANSPORT_AND_COMPLETE_ORIGINAL_CAPTURE"
                     and child["complete_original_error"] is None and child["secondary_errors"] == []
                     and child["completed_original_openings"] == child["expected_original_openings"]
                     == dict(reference=30, properties=76, object=88)[args.entry],
                     "all original source captures and all exact request openings completed")
                need(child["original_inputs_before"] == facts
                     and child["original_inputs_after"] == facts
                     and child["original_programs_modified"] is False
                     and child["original_content_predicates_modified"] is False,
                     "entire original source and strict-content identities unchanged")
                report["status"] = "PASS_SUPERVISED_BOUNDED_TRANSPORT_AND_ORIGINAL_SOURCE_CAPTURE"
            except BaseException as error:
                primary = error
                report["complete_primary"] = error_value(error)
        raw = encode(report)
        write_new(evidence / "report.json", raw)
        emit_complete("complete-supervised-original-source-capture", raw)
    if primary is not None:
        raise primary
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--entry", required=True, choices=tuple(ENTRY_ORDER))
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--transport-output", required=True, type=Path)
    parser.add_argument("--worker", action="store_true")
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode, "original isolated CPython3.12 execution")
    return worker(args) if args.worker else capture(args)


if __name__ == "__main__":
    raise SystemExit(main())
