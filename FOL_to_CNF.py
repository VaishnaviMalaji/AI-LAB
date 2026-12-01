
import re

skolem_count = 0
variable_count = 0


def tokenize(s):
    pattern = r'<->|->|[A-Za-z_][A-Za-z_0-9]*|[()&,|~!∀∃.]'
    return re.findall(pattern, s)


def parse(tokens):
    pos = 0

    def expression():
        nonlocal pos
        return biconditional()

    def biconditional():
        nonlocal pos
        left = implication()
        while pos < len(tokens) and tokens[pos] == '<->':
            pos += 1
            left = ('iff', left, implication())
        return left

    def implication():
        nonlocal pos
        left = disjunction()
        if pos < len(tokens) and tokens[pos] == '->':
            pos += 1
            return ('implies', left, implication())
        return left

    def disjunction():
        nonlocal pos
        left = conjunction()
        while pos < len(tokens) and tokens[pos] == '|':
            pos += 1
            left = ('or', left, conjunction())
        return left

    def conjunction():
        nonlocal pos
        left = unary()
        while pos < len(tokens) and tokens[pos] == '&':
            pos += 1
            left = ('and', left, unary())
        return left

    def unary():
        nonlocal pos

        if pos < len(tokens) and tokens[pos] in ('~', '!'):
            pos += 1
            return ('not', unary())

        if pos < len(tokens) and tokens[pos] in ('∀', '∃'):
            q = tokens[pos]
            pos += 1
            var = tokens[pos]
            pos += 1
            if pos < len(tokens) and tokens[pos] == '.':
                pos += 1
            return ('forall' if q == '∀' else 'exists',
                    var, unary())

        if tokens[pos] == '(':
            pos += 1
            node = expression()
            pos += 1
            return node

        name = tokens[pos]
        pos += 1

        if pos < len(tokens) and tokens[pos] == '(':
            pos += 1
            args = []

            while pos < len(tokens) and tokens[pos] != ')':
                if tokens[pos] == ',':
                    pos += 1
                    continue
                args.append(tokens[pos])
                pos += 1

            pos += 1
            return ('pred', name, args)

        return ('pred', name, [])

    return expression()


def eliminate_implications(f):
    op = f[0] if isinstance(f, tuple) else None

    if op == 'implies':
        a = eliminate_implications(f[1])
        b = eliminate_implications(f[2])
        return ('or', ('not', a), b)

    if op == 'iff':
        a = eliminate_implications(f[1])
        b = eliminate_implications(f[2])
        return (
            'and',
            ('or', ('not', a), b),
            ('or', ('not', b), a)
        )

    if op in ('and', 'or'):
        return (op, eliminate_implications(f[1]),
                eliminate_implications(f[2]))

    if op == 'not':
        return ('not', eliminate_implications(f[1]))

    if op in ('forall', 'exists'):
        return (op, f[1], eliminate_implications(f[2]))

    return f


def move_negations(f, neg=False):
    op = f[0] if isinstance(f, tuple) else None

    if op == 'not':
        return move_negations(f[1], not neg)

    if op in ('and', 'or'):
        new_op = op
        if neg:
            new_op = 'or' if op == 'and' else 'and'

        return (new_op,
                move_negations(f[1], neg),
                move_negations(f[2], neg))

    if op in ('forall', 'exists'):
        if neg:
            new_op = 'exists' if op == 'forall' else 'forall'
        else:
            new_op = op

        return (new_op, f[1], move_negations(f[2], neg))

    if op == 'pred':
        if neg:
            return ('not', f)
        return f

    return f


def standardize(f):
    global variable_count

    op = f[0] if isinstance(f, tuple) else None

    if op in ('forall', 'exists'):
        variable_count += 1
        new_var = f"v{variable_count}"
        body = substitute(f[2], f[1], new_var)
        return (op, new_var, standardize(body))

    if op in ('and', 'or'):
        return (op, standardize(f[1]), standardize(f[2]))

    if op == 'not':
        return ('not', standardize(f[1]))

    return f


def substitute(f, old, new):
    if not isinstance(f, tuple):
        return new if f == old else f

    op = f[0]

    if op == 'pred':
        return ('pred', f[1],
                [new if a == old else a for a in f[2]])

    if op in ('and', 'or'):
        return (op, substitute(f[1], old, new),
                substitute(f[2], old, new))

    if op == 'not':
        return ('not', substitute(f[1], old, new))

    if op in ('forall', 'exists'):
        if f[1] == old:
            return f
        return (op, f[1], substitute(f[2], old, new))

    return f


def skolemize(f, universals=None):
    global skolem_count

    if universals is None:
        universals = []

    if not isinstance(f, tuple):
        return f

    op = f[0]

    if op == 'forall':
        return skolemize(f[2], universals + [f[1]])

    if op == 'exists':
        skolem_count += 1

        if universals:
            skolem = f"f{skolem_count}(" + ",".join(universals) + ")"
        else:
            skolem = f"c{skolem_count}"

        body = substitute(f[2], f[1], skolem)
        return skolemize(body, universals)

    if op in ('and', 'or'):
        return (op, skolemize(f[1], universals),
                skolemize(f[2], universals))

    if op == 'not':
        return ('not', skolemize(f[1], universals))

    return f


def distribute(a, b):
    if isinstance(a, tuple) and a[0] == 'and':
        return ('and',
                distribute(a[1], b),
                distribute(a[2], b))

    if isinstance(b, tuple) and b[0] == 'and':
        return ('and',
                distribute(a, b[1]),
                distribute(a, b[2]))

    return ('or', a, b)


def to_cnf(f):
    if not isinstance(f, tuple):
        return f

    op = f[0]

    if op == 'and':
        return ('and', to_cnf(f[1]), to_cnf(f[2]))

    if op == 'or':
        a = to_cnf(f[1])
        b = to_cnf(f[2])
        return distribute(a, b)

    return f


def format_formula(f):
    if not isinstance(f, tuple):
        return str(f)

    op = f[0]

    if op == 'pred':
        args = []
        for a in f[2]:
            args.append(str(a))
        return f[1] + "(" + ", ".join(args) + ")"

    if op == 'not':
        return "¬" + format_formula(f[1])

    if op == 'and':
        return "(" + format_formula(f[1]) + " ∧ " + format_formula(f[2]) + ")"

    if op == 'or':
        return "(" + format_formula(f[1]) + " ∨ " + format_formula(f[2]) + ")"

    return str(f)


def main():
    global skolem_count, variable_count

    skolem_count = 0
    variable_count = 0

    s = input("Enter First-Order Logic expression: ")

    try:
        f = parse(tokenize(s))
        f = eliminate_implications(f)
        f = move_negations(f)
        f = standardize(f)
        f = skolemize(f)
        f = to_cnf(f)

        print("CNF Expression:")
        print(format_formula(f))

    except (IndexError, ValueError, RecursionError):
        print("Invalid expression")


if __name__ == "__main__":
    main()
