
import re

def parse(expr):
    name, args = expr.strip().split("(", 1)
    args = args[:-1]
    return name.strip(), [
        x.strip() for x in args.split(",")
    ]


def is_variable(x):
    return len(x) == 1 and x.islower()


def unify(pattern, fact, theta=None):
    if theta is None:
        theta = {}

    p_name, p_args = pattern
    f_name, f_args = fact

    if p_name != f_name or len(p_args) != len(f_args):
        return None

    theta = theta.copy()

    for p, f in zip(p_args, f_args):
        if p in theta:
            if theta[p] != f:
                return None
        elif is_variable(p):
            theta[p] = f
        elif p != f:
            return None

    return theta


def apply_substitution(expr, theta):
    name, args = expr
    return (
        name,
        [theta.get(a, a) for a in args]
    )


def format_fact(fact):
    name, args = fact
    return name + "(" + ", ".join(args) + ")"


def find_matches(premises, facts):
    substitutions = [{}]

    for premise in premises:
        new_substitutions = []

        for theta in substitutions:
            current = apply_substitution(premise, theta)

            for fact in facts:
                result = unify(current, fact, theta)

                if result is not None:
                    if result not in new_substitutions:
                        new_substitutions.append(result)

        substitutions = new_substitutions

        if not substitutions:
            break

    return substitutions


def forward_chain(facts, rules, query):
    known_facts = list(facts)

    if query in known_facts:
        print("PROVED")
        print("Reason: Query already exists in knowledge base.")
        return

    while True:
        new_fact_added = False

        for premises, conclusion in rules:
            substitutions = find_matches(
                premises, known_facts
            )

            for theta in substitutions:
                new_fact = apply_substitution(
                    conclusion, theta
                )

                if new_fact not in known_facts:
                    known_facts.append(new_fact)
                    new_fact_added = True

                    if unify(query, new_fact) is not None:
                        print("PROVED")
                        print("Derived facts:")

                        for fact in known_facts:
                            if fact not in facts:
                                print("Derived fact:",
                                      format_fact(fact))
                        return

        if not new_fact_added:
            break

    if query in known_facts:
        print("PROVED")
    else:
        print("NOT PROVED")
        print("Reason: No rule derives the query.")


def main():
    n = int(input("Enter number of facts: "))
    facts = []

    for _ in range(n):
        facts.append(parse(input()))

    r = int(input("Enter number of rules: "))
    rules = []

    for _ in range(r):
        line = input().strip()
        left, right = line.split("->")

        premises = [
            parse(x.strip())
            for x in left.split("&")
        ]

        conclusion = parse(right.strip())
        rules.append((premises, conclusion))

    query = parse(input("Enter query: "))

    forward_chain(facts, rules, query)


if __name__ == "__main__":
    main()
