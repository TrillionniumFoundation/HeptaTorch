# Bounded retries for fixed upstream source capture

Public11 run 51203687754 at commit 67e7a4b3122e1898d61db32d3154a5e2b35c9ee5 failed in step 35 with HTTP 429 while the original custodian fetched an immutable PyTorch source URL. Its complete original terminal and tool result are retained under `continuation/tensor_public_interfaces_v1/native-qualification-v1/actual-67e7a4b3/`. The new Public11 comparisons had not executed.

`bounded_http429.py` loads the exact six pinned original custodian and agreement files. It installs a scoped transport adapter for their unchanged GET calls, retries only HTTP 429 at the existing fixed URLs, and returns the original successful response object. The original code still checks the URL, status, complete byte count, EOF, digest, two distinct commit identities and full saved source equality. All original numerical and native gates remain intact.

Each original GET has at most three attempts. A valid Retry-After delay, expressed as seconds or an HTTP date, is honored; a delay beyond the remaining 900-second retry budget causes the original error to be raised. Missing headers use 15- and 30-second backoffs. Other HTTP errors and transport exceptions are propagated. No alternate host or cached substitute is used. The workflow applies an independent 1200-second process deadline with 15 seconds for termination, and preserves the transport report in the existing full evidence archive.

The workflow first executes 16 finite CPython controls for response identity, delays, exhaustion, nonretryable statuses, exact deadline handling, fixed-request guards and primary-error preservation. These controls use scripted transports and do not constitute real HTTP or native execution. Actual qualification remains governed by the subsequent unchanged native and fixed Torch cases.

Protocol references: [RFC 6585 section 4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4) and [RFC 9110 section 10.2.3](https://www.rfc-editor.org/rfc/rfc9110.html#name-retry-after).
