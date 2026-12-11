#!/usr/bin/env python3
"""Strip trailing commas from JSON on stdin, writing JSON to stdout.

The level editor writes trailing commas (e.g. `{ "bar": 21, "color": 0, }`),
which strict JSON parsers reject. This removes a comma when the next
non-whitespace character is `}` or `]`. Commas inside JSON strings are left
alone, including those after escaped quotes.

Prints the number of removed commas on stderr (this is captured by the
pre-commit hook for its log message).
"""
import sys


def main() -> int:
    data = sys.stdin.buffer.read().decode("utf-8")
    out = []
    removed = 0
    in_str = False
    esc = False
    i, n = 0, len(data)
    while i < n:
        c = data[i]
        if in_str:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
        elif c == '"':
            in_str = True
            out.append(c)
            i += 1
        elif c == ",":
            j = i + 1
            while j < n and data[j] in " \t\r\n":
                j += 1
            if j < n and data[j] in "}]":
                removed += 1
            else:
                out.append(c)
            i += 1
        else:
            out.append(c)
            i += 1
    sys.stdout.buffer.write("".join(out).encode("utf-8"))
    print(removed, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
