
import re

def parse(expr):
    expr = expr.strip()

    if '(' not in expr:
        return expr

    name, args = expr.split('(', 1)
    args = args[:-1]

    result = []
    depth = 0
    start = 0

    for i, ch in enumerate(args):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif ch == ',' and depth == 0:
            result.append(parse(args[start:i].strip()))
            start = i + 1

    if args[start:].strip():
        result.append(parse(args[start:].strip()))

    return (name.strip(), result)


def is_variable(x):
    return isinstance(x, str) and x.islower() and len(x) == 1


def apply_substitution(expr, theta):
    if isinstance(expr, str):
        while expr in theta:
            expr = theta[expr]
        return expr

    name, args = expr
    return (name, [apply_substitution(a, theta) for a in args])


def occurs(var, expr, theta):
    expr = apply_substitution(expr, theta)

    if expr == var:
        return True

    if isinstance(expr, str):
        return False

    return any(occurs(var, a, theta) for a in expr[1])


def unify(e1, e2):
    theta = {}
    equations = [(parse(e1), parse(e2))]

    while equations:
        s, t = equations.pop(0)

        s = apply_substitution(s, theta)
        t = apply_substitution(t, theta)

        if s == t:
            continue

        if is_variable(s):
            if occurs(s, t, theta):
                return None

            theta = {
                k: apply_substitution(v, {s: t})
                for k, v in theta.items()
            }
            theta[s] = t

        elif is_variable(t):
            if occurs(t, s, theta):
                return None

            theta = {
                k: apply_substitution(v, {t: s})
                for k, v in theta.items()
            }
            theta[t] = s

        elif isinstance(s, str) and isinstance(t, str):
            return None

        elif isinstance(s, tuple) and isinstance(t, tuple):
            if s[0] != t[0] or len(s[1]) != len(t[1]):
                return None

            equations = list(zip(s[1], t[1])) + equations

        else:
            return None

    return theta


def format_term(expr):
    if isinstance(expr, str):
        return expr

    name, args = expr
    return name + "(" + ", ".join(format_term(a) for a in args) + ")"


def main():
    e1 = input("Expression 1: ")
    e2 = input("Expression 2: ")

    theta = unify(e1, e2)

    if theta is None:
        print("Expected Result: FAILURE")
    else:
        substitutions = []

        for var, value in theta.items():
            substitutions.append(
                var + " / " + format_term(apply_substitution(value, theta))
            )

        print("MGU: θ = {" + ", ".join(substitutions) + "}")
        print("Result: Unification successful.")


if __name__ == "__main__":
    main()
