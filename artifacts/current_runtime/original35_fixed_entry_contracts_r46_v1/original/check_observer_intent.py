def check_observer_intent(expected, receipt, execution, inputs):
    actual = json.loads(inputs.bind(execution / "intent.json"))
    require(actual == expected and actual["argv"] == receipt["argv"],
            "unchanged complete pre-execution argv and observer identity")
    interpreter = Path(actual["observer_python"]["path"])
    require(interpreter == Path(receipt["argv"][0]).resolve(strict=True),
            "actual requested observer route still resolves to the selected entity")
    inputs.bind(interpreter, actual["observer_python"]["sha256"])
    require(actual["observer_python"] == dict(path=str(interpreter), **inputs.records[str(interpreter)]),
            "complete pre-execution observer bytes and mode unchanged")
