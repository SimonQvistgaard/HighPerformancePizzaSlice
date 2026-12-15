import math
import matplotlib.pyplot as plt

PARAMETRE = dict(alpha=1/3, s=0.22, n=0.01, delta=0.05)
PARNY = dict(alpha=1/3, s=0.30, n=0.01, delta=0.05)
PERIODER = 200
REFORM_T = 20
GRAENSE = 1e-10


def k_stjerne(par):
    """Positiv steady state fra A1: k* = (s/(n+delta))^(1/(1-alpha))."""
    return (par['s'] / (par['n'] + par['delta'])) ** (1 / (1 - par['alpha']))


def naeste_k(k, par):
    """Bevægelsesloven fra A1: k_{t+1} = (s k^alpha + (1-delta) k) / (1+n)."""
    return (par['s'] * k ** par['alpha'] + (1 - par['delta']) * k) / (1 + par['n'])


def simuler(k0, par, parny, periode, perioder=PERIODER):
    """Returnér banen k_0, ..., k_perioder. Overgang i med par for i < periode, ellers parny."""
    bane = [k0]
    for i in range(perioder):
        p = par if i < periode else parny
        bane.append(naeste_k(bane[-1], p))
    return bane


def s_skema(par, parny, periode, perioder=PERIODER):
    """Opsparingsrate s_t for t = 0, ..., perioder."""
    return [par['s'] if t < periode else parny['s'] for t in range(perioder + 1)]


def noegletal(bane, s_liste, par):
    """y_t = k_t^alpha, c_t = (1-s_t) y_t, rho_t = alpha k_t^(alpha-1) - delta."""
    a, d = par['alpha'], par['delta']
    y = [k ** a for k in bane]
    c = [(1 - s) * yt for s, yt in zip(s_liste, y)]
    rho = [a * yt / k - d for yt, k in zip(y, bane)]  # alpha k^(alpha-1) = alpha y / k
    return y, c, rho


def lambda_lin(par):
    """Lineariseret konvergensrate: lambda = 1 - G'(k*) = (1-alpha)(n+delta)/(1+n)."""
    return (1 - par['alpha']) * (par['n'] + par['delta']) / (1 + par['n'])


def loggab(bane, kstar):
    """e_t = ln k_t - ln k*."""
    return [math.log(k) - math.log(kstar) for k in bane]


def lukket_andel(e):
    """l_t = 1 - e_{t+1}/e_t. Beregnes kun, hvor |e_t| >= GRAENSE."""
    return [(t, 1 - e[t + 1] / e[t]) for t in range(len(e) - 1) if abs(e[t]) >= GRAENSE]


if __name__ == '__main__':
    par = PARAMETRE
    parny = PARNY
    kstar = k_stjerne(par)
    kstarny = k_stjerne(parny)
    ystar = kstar ** par['alpha']
    ystarny = kstarny ** parny['alpha']
    print(f'k* = {kstar:.4f}, y* = {ystar:.4f}, k*_ny = {kstarny:.4f}, y*_ny = {ystarny:.4f}')

    forloeb = {}
    for navn, p_efter in (('uden reform', par), ('reform', parny)):
        bane = simuler(kstar, par, p_efter, REFORM_T)
        s_liste = s_skema(par, p_efter, REFORM_T)
        y, c, rho = noegletal(bane, s_liste, par)
        forloeb[navn] = dict(bane=bane, y=y, c=c, rho=rho)

    # Kontrol af periode 19, 20, 21, 50 og 200
    for t in (19, 20, 21, 50, 200):
        for navn, f in forloeb.items():
            print(f'{navn:12s} t={t:3d}: y={f["y"][t]:.4f}, c={f["c"][t]:.4f}, rho={f["rho"][t]:.5f}')

    # Figur med k_t, y_t, c_t og rho_t
    fig, ((ax_k, ax_y), (ax_c, ax_r)) = plt.subplots(2, 2, figsize=(12, 8))

    for navn, f in forloeb.items():
        # Baseline ligger oven på den gamle steady state, så den tegnes tyk og gennemsigtig
        if navn == 'uden reform':
            lw, alfa = 5, 0.5
        else:
            lw, alfa = 2, 1.0
        ax_k.plot(f['bane'], label=navn, lw=lw, alpha=alfa)
        ax_y.plot(f['y'], label=navn, lw=lw, alpha=alfa)
        ax_c.plot(f['c'], label=navn, lw=lw, alpha=alfa)
        ax_r.plot(f['rho'], label=navn, lw=lw, alpha=alfa)

    ax_k.axhline(kstar, color='k', ls=':', lw=1, zorder=0, label='k* gammel')
    ax_k.axhline(kstarny, color='grey', ls='--', lw=1, zorder=0, label='k* ny')
    ax_y.axhline(ystar, color='k', ls=':', lw=1, zorder=0, label='y* gammel')
    ax_y.axhline(ystarny, color='grey', ls='--', lw=1, zorder=0, label='y* ny')

    ax_k.set(title='Kapital pr. arbejder k_t', xlabel='t', ylabel='k_t')
    ax_y.set(title='Output pr. arbejder y_t', xlabel='t', ylabel='y_t')
    ax_c.set(title='Forbrug pr. arbejder c_t', xlabel='t', ylabel='c_t')
    ax_r.set(title='Realrente rho_t', xlabel='t', ylabel='rho_t')
    for ax in (ax_k, ax_y, ax_c, ax_r):
        ax.axvline(REFORM_T, color='grey', ls=':')
        ax.legend()

    fig.tight_layout()
    fig.savefig('a3_forloeb.png', dpi=150)
    plt.show()