def verify_serialized_return(base, expected, saved, actual, fact, returned):
    base.need(type(expected) is bytes and type(saved) is bytes,
              "complete frozen and saved serialization bytes")
    base.need(actual == fact, "whole serialized return physical fact is unchanged")
    base.need(saved == expected, "whole saved return equals frozen original encoded bytes")
    decoded = base.decode(saved)
    base.need(base.encode(decoded) == expected,
              "complete decoded return re-encodes to the original bytes")
    base.need(base.encode(returned) == expected,
              "original returned value stayed unchanged during retention")
    return decoded


