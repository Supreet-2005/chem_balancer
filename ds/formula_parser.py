"""Stack-based chemical formula parser; hash maps (dict) hold element counts.
Handles nested brackets: Ca(OH)2, Fe2(SO4)3, K4[Fe(CN)6].  Time O(len(formula))."""
OPEN, CLOSE = "([{", ")]}"


def _read_int(s, i):
    j = i
    while j < len(s) and s[j].isdigit():
        j += 1
    return (int(s[i:j]) if j > i else 1), j


def parse_formula(formula):
    s = formula.replace(" ", "")
    if not s:
        raise ValueError("Empty formula")
    stack = [{}]                          # each stack level = hash map of counts
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in OPEN:
            stack.append({})
            i += 1
        elif ch in CLOSE:
            if len(stack) == 1:
                raise ValueError(f"Unmatched closing bracket in '{formula}'")
            mult, i = _read_int(s, i + 1)
            top = stack.pop()
            for el, n in top.items():     # multiply group, merge into parent
                stack[-1][el] = stack[-1].get(el, 0) + n * mult
        elif ch.isupper():
            j = i + 1
            while j < len(s) and s[j].islower():
                j += 1
            el = s[i:j]
            n, i = _read_int(s, j)
            stack[-1][el] = stack[-1].get(el, 0) + n
        else:
            raise ValueError(f"Invalid character '{ch}' in '{formula}'")
    if len(stack) != 1:
        raise ValueError(f"Unmatched opening bracket in '{formula}'")
    return stack[0]
