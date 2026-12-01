from functools import cache

inp = open("input.txt").read().splitlines()
mapping = {l[:3]: l[5:].split() for l in inp}

@cache
def find_num_paths(curr):
    if curr == "out":
        return 1
    return sum(find_num_paths(n) for n in mapping[curr])


@cache
def find_num_paths_2(curr, state):
    dac, fft = state
    if curr == "out":
        return int(dac and fft)
    new_state = dac or curr == "dac", fft or curr == "fft"
    return sum(find_num_paths_2(n, new_state) for n in mapping[curr])


print(find_num_paths("you"))
print(find_num_paths_2("svr", (False, False)))
