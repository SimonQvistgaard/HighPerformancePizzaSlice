import matplotlib.pyplot as plt

a = 1/3
s = 0.22
n = 0.01
g = 0.02
delta = 0.05
D = (1 + n) * (1 + g)
T = 200
x0 = 1.0
P = [-1, 0, 0.5]


def f(x, p):
    if p == 0:
        return x ** a
    return (a * x**p + (1 - a)) ** (1 / p)


def theta(x, p):
    if p == 0:
        return a
    return a * x**p / (a * x**p + (1 - a))


def simuler(x0, p):
    x = [x0]
    for _ in range(T):
        xt = x[-1]
        x.append((s * f(xt, p) + (1 - delta) * xt) / D)
    return x


if __name__ == '__main__':
    baner = {p: simuler(x0, p) for p in P}

    plt.figure()
    for p in P:
        plt.plot(baner[p], label=f"p = {p}")
    plt.xlabel("t")
    plt.ylabel("$x_t$")
    plt.title("Kapital pr. effektiv arbejder")
    plt.legend()

    plt.figure()
    for p in P:
        plt.plot([theta(xt, p) for xt in baner[p]], label=f"p = {p}")
    plt.xlabel("t")
    plt.ylabel(r"$\theta_K$")
    plt.title("Kapitalandel")
    plt.legend()

    plt.show()