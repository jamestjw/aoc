import sys

lines = open(sys.argv[1]).read().strip().splitlines()

chars = "roygbv"


def solve(inp: str) -> str:
    for i in range(len(inp)):
        instr, rest = inp[: (i + 1)], inp[(i + 1) :]
        wildcards: dict[int, str | None] = {
            i: None for i, c in enumerate(instr) if c == "?"
        }
        stop = False
        while not stop and rest:
            for i, (instr_char, rest_char) in enumerate(zip(instr, rest)):
                if instr_char == rest_char or rest_char == "?":
                    continue

                elif instr_char == "?":
                    if wildcards[i]:
                        if wildcards[i] != rest_char:
                            stop = True
                            break
                        else:
                            continue
                    else:
                        wildcards[i] = rest_char
                else:
                    # no match
                    stop = True
                    break

            if not stop:
                rest = rest[len(instr) :]

        if len(rest) == 0:
            return instr

    # haha should never happen
    return ""


print(sum(len(solve(line)) for line in lines))
print(len(solve("".join(lines))))
