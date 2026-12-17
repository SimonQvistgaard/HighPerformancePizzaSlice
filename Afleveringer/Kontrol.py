"""Kontrol af simulationskoden (afsnittet 'Kontrol og fremstilling').

1) Ét tidsskridt regnet i hånden sammenlignet med koden (A3, t = 20 -> 21)
2) Steady states indsat i modellens ligninger (del A, B og C2)
3) En reform, der lader parameteren være uændret, genskaber forløbet uden reform
"""
import A_kode as A
import B_kode as B

# ---------- 1) Tidsskridt i hånden (A3) ----------
par, parny = A.PARAMETRE, A.PARNY
kstar = A.k_stjerne(par)
reform = A.simuler(kstar, par, parny, A.REFORM_T)

k20 = 7.0211                                   # håndregning med 4 decimaler
k21_haand = (0.30 * k20 ** (1/3) + 0.95 * k20) / 1.01
print('1) Tidsskridt t=20 -> 21 i A3')
print(f'   k21 i hånden = {k21_haand:.4f}')
print(f'   k21 i koden  = {reform[21]:.4f}')
print(f'   forskel      = {abs(k21_haand - reform[21]):.1e}\n')

# ---------- 2) Steady states indsat ----------
print('2) Steady states indsat i balancebetingelsen')
# Del A: s k^alpha = (n+delta) k
v = par['s'] * kstar ** par['alpha']
h = (par['n'] + par['delta']) * kstar
print(f'   A: k* = {kstar:.4f}: s k^a = {v:.5f}, (n+d) k = {h:.5f}')
print(f'      G(k*) - k* = {A.naeste_k(kstar, par) - kstar:.1e}')

# Del B: s x^alpha = q x
pB = B.PAR
for s, g in ((0.22, 0.02), (0.30, 0.02), (0.22, 0.03)):
    x = B.x_stjerne(pB, s=s, g=g)
    print(f'   B (s={s}, g={g}): x* = {x:.4f}: s x^a = {s * x ** pB["alpha"]:.5f}, '
          f'q x = {B.q_fn(pB, g) * x:.5f}')

# Del C2: s f_p(x) = q x
a, s, q = 1/3, 0.22, B.q_fn(pB, 0.02)
f = {-1: lambda x: 1 / (a / x + (1 - a)),
     0: lambda x: x ** a,
     0.5: lambda x: (a * x ** 0.5 + 1 - a) ** 2}
x_c = {-1: (s / q - a) / (1 - a),
       0: (s / q) ** (1 / (1 - a)),
       0.5: ((1 - a) / ((q / s) ** 0.5 - a)) ** 2}
for p in (-1, 0, 0.5):
    x = x_c[p]
    print(f'   C2 (p={p}): x* = {x:.4f}: s f_p(x) = {s * f[p](x):.5f}, q x = {q * x:.5f}')
print()

# ---------- 3) Reform uden ændring ----------
print('3) Reform uden ændring genskaber grundforløbet')
basis = A.simuler(kstar, par, par, A.PERIODER + 1)        # ingen reform i perioden
test = A.simuler(kstar, par, dict(par), A.REFORM_T)       # "reform" med samme s
print(f'   A: max |k_test - k_basis| = {max(abs(u - w) for u, w in zip(test, basis)):.1e}')

xB = B.x_stjerne(pB)
xb, Ab = B.simuler(xB, pB)
xt, At = B.simuler(xB, pB, s_ny=pB['s'], g_ny=pB['g'])
print(f'   B: max |x_test - x_basis| = {max(abs(u - w) for u, w in zip(xt, xb)):.1e}, '
      f'max |A_test - A_basis| = {max(abs(u - w) for u, w in zip(At, Ab)):.1e}')
