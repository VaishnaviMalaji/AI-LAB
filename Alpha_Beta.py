
def alpha_beta(values, depth, index, alpha, beta, maximizing):

    if depth == 0:
        return values[index]

    if maximizing:
        best = float('-inf')

        for i in range(2):
            value = alpha_beta(
                values, depth - 1, index * 2 + i,
                alpha, beta, False
            )

            best = max(best, value)
            alpha = max(alpha, best)

            if alpha >= beta:
                break

        return best

    else:
        best = float('inf')

        for i in range(2):
            value = alpha_beta(
                values, depth - 1, index * 2 + i,
                alpha, beta, True
            )

            best = min(best, value)
            beta = min(beta, best)

            if alpha >= beta:
                break

        return best


def main():
    depth = int(input())
    values = list(map(int, input().split()))

    if depth < 1 or len(values) != 2 ** depth:
        print("Invalid input")
        return

    result = alpha_beta(
        values, depth, 0,
        float('-inf'), float('inf'), True
    )

    print(result)


if __name__ == "__main__":
    main()
