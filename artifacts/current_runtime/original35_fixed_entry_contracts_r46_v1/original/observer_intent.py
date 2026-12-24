def observer_intent(command, execution, inputs):
    interpreter = Path(command[0]).resolve(strict=True)
    inputs.bind(interpreter)
    value = dict(argv=command, observer_python=dict(path=str(interpreter),
                 **inputs.records[str(interpreter)]))
    path = execution / "intent.json"
    require(not path.exists(), "new pre-execution observer intent only")
    dump(path, value)
    raw = inputs.bind(path)
    return value, dict(path=execution.name + "/intent.json", bytes=len(raw), sha256=sha(raw))
