
class RetryingOpen:
    """Only retry opening the exact next original idempotent GET."""
    def __init__(self, open_once, sequence, output, capture_deadline):
        self.open_once, self.sequence = open_once, sequence
        self.output = Path(output).absolute()
        need(self.output.resolve() == self.output and not self.output.exists(),
             "fresh canonical transport attempts directory")
        self.output.mkdir(parents=True)
        self.capture_deadline = capture_deadline
        self.completed = 0
        self.records = []
        self.active_phase = "capture"
        self.active_deadline = capture_deadline

    def arm(self, deadline, phase):
        self.active_phase, self.active_deadline = phase, deadline
        alarm_deadline(deadline)

    def interrupted(self, number, frame):
        raise TransportDeadline("fixed upstream " + self.active_phase + " deadline expired")

    def save_attempt(self, row, body=None):
        ordinal = len(self.records)
        if body is not None:
            row["complete_returned_HTTP_error_body"] = write_new(
                self.output / ("%04d-http-error-body.bin" % ordinal), body)
            emit_complete("http-error-body-%04d" % ordinal, body)
        raw = encode(row)
        fact = write_new(self.output / ("%04d-attempt.json" % ordinal), raw)
        self.records.append(dict(ordinal=ordinal, fact=fact, value=row))
        emit_complete("http-attempt-%04d" % ordinal, raw)

    def open(self, request, *args, **kwargs):
        need(isinstance(request, urllib.request.Request) and not args
             and set(kwargs) == {"timeout"} and kwargs["timeout"] == 60,
             "unchanged original urllib Request and timeout contract")
        need(self.completed < len(self.sequence), "no additional unplanned source requests")
        fixed = self.sequence[self.completed]
        headers = dict(request.headers)
        need(request.get_method() == "GET" and request.data is None
             and request.full_url == fixed["url"]
             and {k.lower(): v for k, v in headers.items()} == {"user-agent": fixed["user_agent"]}
             and request.unredirected_hdrs == {}, "exact original idempotent URL and configured headers")
        opening_deadline = min(self.capture_deadline, time.monotonic() + 180)
        self.arm(opening_deadline, "opening")
        try:
            for attempt in range(1, 6):
                remaining = opening_deadline - time.monotonic()
                if remaining <= 0:
                    raise TransportDeadline("fixed opening deadline expired before a request")
                current = urllib.request.Request(request.full_url, data=None, headers=headers,
                    origin_req_host=request.origin_req_host, unverifiable=request.unverifiable, method="GET")
                need(current.full_url == request.full_url and current.headers == headers,
                     "each attempt has the identical original URL and configured headers")
                row = dict(schema="heptatorch.fixed-upstream.http-attempt.v1",
                    request_ordinal=self.completed, attempt=attempt,
                    url=request.full_url, configured_headers=headers,
                    method="GET", original_timeout_seconds=60,
                    effective_timeout_seconds=min(60.0, remaining),
                    request_opening_deadline_seconds=180, capture_deadline_seconds=900)
                started = time.monotonic()
                try:
                    response = self.open_once(current, timeout=min(60.0, remaining))
                except urllib.error.HTTPError as error:
                    row["complete_original_error"] = error_value(error)
                    row["returned_HTTP_error"] = dict(code=error.code, reason=str(error.reason),
                        url=error.geturl(),
                        complete_header_items=list(error.headers.raw_items()) if error.headers is not None else [])
                    chunks = []
                    complete = False
                    try:
                        while True:
                            piece = error.read(65536)
                            if not piece:
                                complete = True
                                break
                            chunks.append(piece)
                    except BaseException as body_error:
                        row["HTTP_error_body_retention_error"] = error_value(body_error)
                    finally:
                        error.close()
                    row["HTTP_error_body_complete"] = complete
                    row["elapsed_opening_seconds"] = time.monotonic() - started
                    retry = retry_after(error.headers, time.time())
                    row["Retry_After"] = retry
                    delay = max(float(POLICY["backoff_seconds"][min(attempt - 1, 3)]),
                                retry["required_delay_seconds"])
                    remaining = opening_deadline - time.monotonic()
                    eligible = (error.code in POLICY["retry_http_statuses"]
                                and error.geturl() == request.full_url and complete
                                and attempt < 5 and not retry["exceeds_finite_opening_deadline"]
                                and delay < remaining)
                    row["retry_permitted"] = eligible
                    row["delay_before_retry_seconds"] = delay if eligible else None
                    row["remaining_opening_seconds"] = max(0.0, remaining)
                    self.save_attempt(row, b"".join(chunks))
                    if not eligible:
                        raise
                    time.sleep(delay)
