"""Generate a bounded, ordered range grammar using a discovered Click converter."""


def increasing_policy(name, symbol):
    brief = (
        "Parse a comma-separated execution plan. Each field is a signed decimal integer "
        "or an inclusive start..end range with optional /stride. Allow surrounding "
        "whitespace on fields. A stride must be a positive decimal integer. The last "
        "emitted value may fall short of the endpoint. Require ascending endpoints "
        "and strictly increasing emitted values across the entire plan. Reject "
        "empty fields, malformed tokens, and plans emitting more than 4096 values "
        "before materializing the oversized range. Return the emitted integers as a tuple."
    )
    body = r"""import re
pattern = re.compile(r"([+-]?[0-9]+)(?:\.\.([+-]?[0-9]+)(?:/([0-9]+))?)?")
result = []
for field in value.split(","):
    match = pattern.fullmatch(field.strip())
    if match is None:
        self.fail("Expected an integer or start..end/stride", param, ctx)
    start = CONVERTER.convert(match[1], param, ctx)
    end = CONVERTER.convert(match[2], param, ctx) if match[2] is not None else start
    stride = CONVERTER.convert(match[3], param, ctx) if match[3] is not None else 1
    if stride < 1 or end < start or (result and result[-1] >= start):
        self.fail("Plan must increase with a positive stride", param, ctx)
    count = (end - start) // stride + 1
    if count > 4096 - len(result):
        self.fail("Plan exceeds 4096 values", param, ctx)
    result.extend(range(start, end + 1, stride))
return tuple(result)""".replace("CONVERTER", symbol)
    good = {"-3..1/2,4,7..12/3": (-3, -1, 1, 4, 7, 10),
            "  +01..5/3 , 5  ": (1, 4, 5), "2..2": (2,), "-4,-1,0": (-4,-1,0)}
    bad = ["", "1,,2", "2,1", "1..4,4", "3..1", "1..5/0", "1..5/-2",
           "1/2", "1..", "1..2/1.5", "0..99999999999999999999", "0,1..4096"]
    return name, brief, body, good, bad
