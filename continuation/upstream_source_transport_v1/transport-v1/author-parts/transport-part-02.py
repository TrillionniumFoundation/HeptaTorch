
def load_inputs(root, expected_sha256):
    root = Path(root).resolve(strict=True)
    need(len(expected_sha256) == 64 and all(c in "0123456789abcdef" for c in expected_sha256),
         "explicit complete input identity")
    raw, fact = whole(root / INPUT_PATH)
    need(hashlib.sha256(raw).hexdigest() == expected_sha256, "complete transport input SHA256")
    inputs = json.loads(raw)
    need(inputs["schema"] == "heptatorch.fixed-upstream.bounded-http-transport-input.v1"
         and inputs["policy"] == POLICY and set(inputs["entries"]) == set(ENTRY_ORDER)
         and set(inputs["agreements"]) == set(ENTRY_ORDER), "fixed transport protocol and original sources")
    pins = [inputs["transport_program"], inputs["original_supervisor"]]
    pins += [inputs["entries"][k] for k in ("reference", "properties", "object")]
    pins += [inputs["agreements"][k] for k in ("reference", "properties", "object")]
    need(len({p["path"] for p in pins}) == 8, "all eight exact source inputs")
    complete, facts = {}, {INPUT_PATH: fact}
    for pin in pins:
        data, observed = read_pin(root, pin)
        complete[pin["path"]] = data
        facts[pin["path"]] = observed
        if pin["path"].endswith(".py"):
            compile(data, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
    need(Path(__file__).resolve() == root / inputs["transport_program"]["path"],
         "actual complete transport entry")
    return root, inputs, complete, facts


def request_sequence(inputs, complete, entry):
    rows = []
    for kind in ENTRY_ORDER[entry]:
        profile = json.loads(complete[inputs["agreements"][kind]["path"]])
        need(profile["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
             and profile["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
             and len(profile["files"]) == COUNTS[kind]
             and len({r["path"] for r in profile["files"]}) == COUNTS[kind],
             "all original source pairs at the same two immutable commits")
        for source in profile["files"]:
            relative = PurePosixPath(source["path"])
            need(not relative.is_absolute() and str(relative) == source["path"]
                 and all(p not in ("", ".", "..") for p in relative.parts),
                 "original public upstream path")
            need(type(source["bytes"]) is int and source["bytes"] > 0
                 and len(source["sha256"]) == 64
                 and all(c in "0123456789abcdef" for c in source["sha256"]),
                 "whole original content identity")
            for key in ("source_commit", "wheel_git_commit"):
                rows.append(dict(url="https://raw.githubusercontent.com/pytorch/pytorch/" +
                                 profile[key] + "/" + source["path"],
                                 user_agent=USER_AGENTS[kind], original_module=inputs["entries"][kind],
                                 expected_content={k: source[k] for k in ("bytes", "sha256")}))
    need(len(rows) == dict(reference=30, properties=76, object=88)[entry],
         "original complete request sequence")
    return rows


class TransportDeadline(TimeoutError):
    pass


def alarm_deadline(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TransportDeadline("fixed upstream transport deadline expired")
    signal.setitimer(signal.ITIMER_REAL, remaining)


def retry_after(headers, wall_time):
    values = [] if headers is None else list(headers.get_all("Retry-After", []))
    parsed, invalid = [], []
    unbounded = False
    for value in values:
        text = value.strip()
        if text.isascii() and text.isdecimal():
            if len(text) > 12:
                unbounded = True
            else:
                parsed.append(float(int(text)))
            continue
        try:
            stamp = email.utils.parsedate_to_datetime(text)
            if stamp.tzinfo is None:
                raise ValueError("HTTP-date requires an explicit time zone")
            seconds = max(0.0, stamp.timestamp() - wall_time)
            if not math.isfinite(seconds):
                raise ValueError("finite Retry-After date")
            parsed.append(seconds)
        except (TypeError, ValueError, OverflowError) as error:
            invalid.append(dict(value=value, error=repr(error)))
    return dict(complete_values=values, parsed_seconds=parsed,
                invalid_values=invalid, exceeds_finite_opening_deadline=unbounded,
                required_delay_seconds=max(parsed, default=0.0))

