                except BaseException as error:
                    row["complete_original_error"] = error_value(error)
                    row["retry_permitted"] = False
                    row["elapsed_opening_seconds"] = time.monotonic() - started
                    self.save_attempt(row)
                    raise
                else:
                    try:
                        if time.monotonic() >= opening_deadline:
                            raise TransportDeadline("original opening completed beyond its fixed deadline")
                        row["opening_returned"] = True
                        row["returned_status"] = response.status
                        row["returned_URL"] = response.geturl()
                        row["elapsed_opening_seconds"] = time.monotonic() - started
                        row["retry_permitted"] = False
                        row["content_identity_validated_here"] = False
                        self.save_attempt(row)
                    except BaseException as primary:
                        try:
                            response.close()
                        except BaseException as cleanup:
                            primary.add_note("original response cleanup also failed: " + repr(cleanup))
                        raise
                    self.completed += 1
                    return response
            raise AssertionError("fixed five-attempt opening exhausted without an original verdict")
        finally:
            remaining = self.capture_deadline - time.monotonic()
            if remaining > 0:
                self.arm(self.capture_deadline, "capture")
            else:
                signal.setitimer(signal.ITIMER_REAL, 0)


def recheck_inputs(root, facts):
    current = {}
    for relative, before in facts.items():
        raw, after = whole(root / relative)
        need(after == before, "entire original input and physical identity unchanged")
        current[relative] = after
    return current


def load_module(root, pin, raw, name):
    path = root / pin["path"]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def worker(args):
    root, inputs, complete, facts = load_inputs(args.repository, args.input_sha256)
    output = args.output.absolute()
    evidence = args.transport_output.absolute() / "worker"
    need(output.resolve() == output and not output.exists(),
         "original capture target remains fresh and canonical")
    need(evidence.resolve() == evidence and not evidence.exists(), "fresh canonical worker evidence")
    evidence.mkdir(parents=True)
    sequence = request_sequence(inputs, complete, args.entry)
    original_open = urllib.request.urlopen
    original_argv = sys.argv[:]
    original_handler = signal.getsignal(signal.SIGALRM)
    need(signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0),
         "dedicated child has no other wall-clock timer")
    transport = RetryingOpen(original_open, sequence, evidence / "attempts", time.monotonic() + 900)
    report = dict(schema="heptatorch.fixed-upstream.transport-worker.v1", status="FAIL",
        entry=args.entry, original_program=inputs["entries"][args.entry],
        original_inputs_before=facts, complete_requested_sequence=sequence,
        complete_original_error=None, secondary_errors=[], complete_attempts=[],
        original_programs_modified=False, original_content_predicates_modified=False,
        numerical_qualification=False, native_executed=False, Torch_executed=False)
    primary = None
    try:
        signal.signal(signal.SIGALRM, transport.interrupted)
        transport.arm(transport.capture_deadline, "capture")
        urllib.request.urlopen = transport.open
        pin = inputs["entries"][args.entry]
        sys.argv = [str(root / pin["path"]), "--output", str(output)]
        namespace = dict(__name__="__main__", __file__=str(root / pin["path"]),
                         __package__=None, __cached__=None)
        exec(compile(complete[pin["path"]], str(root / pin["path"]), "exec",
                     dont_inherit=True, optimize=0), namespace)
        need(transport.completed == len(sequence), "every original request returned through its fixed sequence")
        reports = ["report.json"] if args.entry == "reference" else ["original/report.json", "report.json"]
        if args.entry == "object":
            reports.append("object-source-report.json")
        report["complete_original_capture_reports"] = {}
        for relative in reports:
            raw, fact = whole(output / relative)
            report["complete_original_capture_reports"][relative] = dict(fact=fact, value=json.loads(raw))
        report["status"] = "PASS_BOUNDED_TRANSPORT_AND_COMPLETE_ORIGINAL_CAPTURE"
    except BaseException as error:
        primary = error
        report["complete_original_error"] = error_value(error)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        urllib.request.urlopen = original_open
        sys.argv = original_argv
        signal.signal(signal.SIGALRM, original_handler)
        report["complete_attempts"] = transport.records
        report["completed_original_openings"] = transport.completed
        report["expected_original_openings"] = len(sequence)
        try:
            report["original_inputs_after"] = recheck_inputs(root, facts)
        except BaseException as error:
            report["secondary_errors"].append(error_value(error))
            report["status"] = "FAIL"
            if primary is None:
                primary = error
        raw = encode(report)
        write_new(evidence / "report.json", raw)
        emit_complete("complete-original-transport-worker", raw)
    if primary is not None:
        raise primary
    return 0

