def replay(binary, expected, directory, native, NativeSession, NativeError):
    request = (native / "requests.frames.bin").read_bytes()
    response = (native / "responses.frames.bin").read_bytes()
    session = NativeSession(binary, expected_sha256=expected, trace_directory=directory, timeout=15)
    offset, frames = 0, 0
    try:
        while offset < len(request):
            require(request[offset:offset + 8] == b"HTOWNR01", "complete recorded request framing")
            size = struct.unpack_from("<Q", request, offset + 8)[0]
            body = request[offset + 16:offset + 16 + size]
            require(len(body) == size, "complete recorded request body")
            try:
                session.exchange(body)
            except NativeError:
                pass
            offset += 16 + size
            frames += 1
    finally:
        session.close()
    require((directory / "requests.frames.bin").read_bytes() == request
            and (directory / "responses.frames.bin").read_bytes() == response,
            "complete deterministic native wire replay")
    return frames
