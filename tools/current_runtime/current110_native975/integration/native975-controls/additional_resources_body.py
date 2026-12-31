def resources(binary, path, cas, wire, observer, sample, reference):
    limited = SimpleNamespace(**{name: getattr(wire, name) for name in ("packet", "parse", "Payload", "reference")},
                              Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=24 << 20))
    run = s.Run(binary, path, cas, limited, observer)
    failures, recoveries = [], []
    try:
        run.call([], label="initialize")
        limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
        (path / "child-limits.txt").write_bytes(limits)
        line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
        s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "actual child allocation limit")
        large = [4096, 4096]
        populations = [
            ("unary-smallint-output-d" + str(dtype), cases.make(dtype, large, [0, 0], words=[1]),
             cases.make(dtype, [1, 1], [1, 1], words=[0]), False, dtype)
            for dtype in (9, 10, 11, 12)
        ]
        for name, left, right, gradient, dtype in populations:
            sources = [run.call([s.create(wire, recipe)], label=f"resources/{name}-input{index}")[0]["value"]
                       for index, recipe in enumerate((left, right))]
            if gradient:
                run.call([(202, 1, 1, sources[0])], label=f"resources/{name}-requires-grad")
            for action in range(1, 2):
                run.call([operation(*sources, action)], label=f"resources/{name}-a{action}", error=3)
                failures.append(dict(stage=name, action=action, status=3, differentiable_input=gradient,
                    child_address_limit_bytes=24 << 20, requested_logical_shape=large))
            run.call([(147, 1, 5, handle) for handle in sources], label=f"resources/{name}-release-inputs")
            recovery = n.execute(run, sample[dtype], reference[dtype], -1)
            recoveries.append(recovery)
        s.save(path.parent / "resource-recoveries.json", recoveries)
        return dict(run.finish(), name=path.name), dict(failures=failures, recoveries=recoveries,
            identical_request_recovery=False, smaller_recovery_calls=sum(row["calls"] for row in recoveries))
    except BaseException:
        run.failure()
        raise

