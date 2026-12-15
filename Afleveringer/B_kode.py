import math
import matplotlib.pyplot as plt

PAR = dict(alpha=1/3, s=0.22, n=0.01, delta=0.05, g=0.02)
PERIODER = 200
REFORM_T = 20


def q_fn(par, g):
    """q = (1+n)(1+g) - 1 + delta."""
    return (1 + par['n']) * (1 + g) - 1 + par['delta']


def x_stjerne(par, s=None, g=None):
    """Positiv intensiv steady state: x* = (s/q)^(1/(1-alpha))."""
    s = par['s'] if s is None else s
    g = par['g'] if g is None else g
    return (s / q_fn(par, g)) ** (1 / (1 - par['alpha']))


def G(x, s, g, par):
    """Bevægelsesloven fra B1: x_{t+1} = (s x^alpha + (1-delta) x) / ((1+n)(1+g))."""
    return (s * x ** par['alpha'] + (1 - par['delta']) * x) / ((1 + par['n']) * (1 + g))


def G_mark(x, s, g, par):
    """G'(x) = (alpha s x^(alpha-1) + 1 - delta) / ((1+n)(1+g))."""
    return (par['alpha'] * s * x ** (par['alpha'] - 1) + 1 - par['delta']) / ((1 + par['n']) * (1 + g))


def simuler(x0, par, s_ny=None, g_ny=None):
    """Returnér x_t og A_t for t = 0, ..., PERIODER. Reform i periode REFORM_T.
    Overgang t bruger s_t og g_t, og A_{t+1} = (1+g_t) A_t."""
    s_ny = par['s'] if s_ny is None else s_ny
    g_ny = par['g'] if g_ny is None else g_ny
    x, A = [x0], [1.0]
    for t in range(PERIODER):
        s = par['s'] if t < REFORM_T else s_ny
        g = par['g'] if t < REFORM_T else g_ny
        x.append(G(x[-1], s, g, par))
        A.append(A[-1] * (1 + g))
    return x, A


def y_pr_arbejder(x, A, par):
    """y_t = Y_t/L_t = A_t x_t^alpha."""
    return [At * xt ** par['alpha'] for xt, At in zip(x, A)]


if __name__ == '__main__':
    par = PAR
    xgl = x_stjerne(par)

    # ---- B2: to eksperimenter fra den gamle steady state ----
    eksperimenter = {
        'uden ændring': dict(s_ny=None, g_ny=None),
        's til 0,30': dict(s_ny=0.30, g_ny=None),
        'g til 0,03': dict(s_ny=None, g_ny=0.03),
    }

    print(f'x* gammel = {xgl:.4f}')
    print(f's til 0,30: x* ny = {x_stjerne(par, s=0.30):.4f}')
    print(f'g til 0,03: x* ny = {x_stjerne(par, g=0.03):.4f}')

    fig, (ax_x, ax_y) = plt.subplots(1, 2, figsize=(12, 4.5))
    for navn, ex in eksperimenter.items():
        x, A = simuler(xgl, par, ex['s_ny'], ex['g_ny'])
        y = y_pr_arbejder(x, A, par)
        ax_x.plot(x, label=navn)
        ax_y.plot(y, label=navn)
    for ax in (ax_x, ax_y):
        ax.axvline(REFORM_T, color='grey', ls=':')
        ax.legend()
    ax_x.set(title='Intensiv kapital x_t', xlabel='t', ylabel='x_t')
    ax_y.set(title='Produktion pr. arbejder y_t (log-skala)', xlabel='t', ylabel='y_t', yscale='log')
    fig.tight_layout()
    fig.savefig('b2_baner.png', dpi=150)

    # ---- B3: lokal approksimation og loggab ----
    m = G_mark(xgl, par['s'], par['g'], par)
    lam = 1 - m
    t_half = math.log(0.5) / math.log(m)

    x, _ = simuler(0.9 * xgl, par)
    e = [math.log(xt) - math.log(xgl) for xt in x]
    t_first = next(t for t, et in enumerate(e) if abs(et) <= 0.5 * abs(e[0]))

    print(f'm = {m:.5f}, lambda = {lam:.5f}, ln m = {math.log(m):.5f}')
    print(f'halveringstid (lokal) = {t_half:.2f}')
    print(f'første t med halvdelen tilbage (eksakt) = {t_first}')
    print(f'e_1/e_0 = {e[1] / e[0]:.5f}  (lokal m = {m:.5f})')

    fig2, ax = plt.subplots(figsize=(7, 4))
    ax.plot(e, label='e_t (eksakt)')
    ax.plot([e[0] * m ** t for t in range(len(e))], ls='--', label='lokal: e_0 m^t')
    ax.axhline(0.5 * e[0], color='grey', ls=':', label='halvdelen af e_0')
    ax.axvline(t_half, color='k', ls=':', label='halveringstid (lokal)')
    ax.axvline(t_first, color='r', ls='--', label='første t (eksakt)')
    ax.set(title='Loggab e_t, start x_0 = 0,9 x*', xlabel='t', ylabel='e_t')
    ax.legend()
    fig2.tight_layout()
    fig2.savefig('b3_loggab.png', dpi=150)

    plt.show()