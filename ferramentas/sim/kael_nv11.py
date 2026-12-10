"""Kael nível 11: antes (Blood Eating por acerto), agora (cura em etapas + Flurry de 3 golpes) e moeda nível 2.

Nível 11: Des 20, Sab 16, Con 16, PB 4, 91 PV, CA 18. Bordão +2: +11, d8+7. Desarmado: +9, d8+5.
Moeda (nível 1): combo até 3, Blood Slayer 6 PV, Flurry 4 PV (1 grátis por moeda). Sem a cláusula do combo.
Moeda nível 2 (Haste de sangue): +2 no mod. de Des (acerto, dano, CA 20, saves de Des), deslocamento dobrado,
uma ação bônus extra (Flurry + cura, 2 Flurries ou 2 curas). Cura amarrada ao dano da ação (2 bordões);
duas curas = a conversão aplicada duas vezes sobre a mesma pool.
Antes: Blood Eating = Sab + 2 por acerto na moeda (exceto o acerto do Blood Slayer), até a vida cheia, Flurry de 2.
"""
import random, statistics as st

PV = 91; SAB = 3
B33 = int(0.33 * PV); CAP = int(0.66 * PV); PISO = round(PV / 6)
CAS = [11, 12, 15, 16, 18, 20, 22, 24, 25]

def d(n, f): return sum(random.randint(1, f) for _ in range(n))

def golpe(b, die, mod, ca, combo):
    a = random.randint(1, 20)
    if a == 1: return 0, False
    crit = a >= (19 if combo else 20)
    if not crit and a + b - combo < ca: return 0, False
    m = 2 if crit else 1
    return d(m, die) + mod + (d(m, 4) if combo == 2 else 0) + (d(m, 8) if combo == 3 else 0), True

def cura_etapas(pv, pool):
    ini = pv
    while pool >= 3 and pv <= B33: pool -= 3; pv += 2
    if pv <= B33 and pool > 0: pv += round(pool * 2 / 3); pool = 0
    if pool > 0 and pv < CAP: pv = min(CAP, pv + round(pool / 3))
    return max(pv, ini) - ini

VAR = {
    'antes':  dict(bonus=0, flurry=2, ba=1, regra='antes', ca=18),
    'agora':  dict(bonus=0, flurry=3, ba=1, regra='nova', ca=18),
    'moeda2': dict(bonus=2, flurry=3, ba=2, regra='nova', ca=20),
}

def luta(v, ca, rounds=4, inc=0, pv=PV, T=5, heavy=False, save_alvo=5, cd=15):
    V = VAR[v]; sb, sd = 11 + V['bonus'], 7 + V['bonus']; ub, ud = 9 + V['bonus'], 5 + V['bonus']
    combo = 0; gratis = True; R = dict(dano=0, cura=0, custo=0, stun=0, tent=0, caiu=False)
    for r in range(rounds):
        pool = 0; strike = False; houve = False
        def bater(b, die, mod, conta):
            nonlocal combo, pool, strike, pv, houve
            dm, hit = golpe(b, die, mod, ca, combo)
            if not hit: return
            houve = True; R['dano'] += dm
            if conta: pool += dm
            trig = False
            if not strike:
                if combo < 3 and pv - 6 >= PISO:
                    pv -= 6; R['custo'] += 6; combo += 1; strike = trig = True
                elif combo >= 3 and heavy and pv - 5 >= PISO:
                    pv -= 5; R['custo'] += 5; strike = True; R['tent'] += 1
                    if random.randint(1, 20) + save_alvo < cd: R['stun'] += 1
            if V['regra'] == 'antes' and not trig and pv < PV:
                g = min(SAB + 2, PV - pv); pv += g; R['cura'] += g
        bater(sb, 8, sd, True); bater(sb, 8, sd, True)
        for _ in range(V['ba']):
            c = cura_etapas(pv, pool) if V['regra'] == 'nova' else 0
            pode = gratis or pv - 4 >= PISO
            if c > 0 and inc and (c >= T or not pode):
                pv += c; R['cura'] += c
            elif pode:
                if gratis: gratis = False
                else: pv -= 4; R['custo'] += 4
                for _ in range(V['flurry']): bater(ub, 8, ud, False)
        if not houve: combo = 0
        if inc:
            p = max(0.35, 1 - 0.2 * r); t = 0
            for _ in range(3):                     # ~14/round na CA 18 do nível 11
                if random.random() > p: continue
                a = random.randint(1, 20)
                if a == 20: t += d(2, 10) + 5
                elif a != 1 and a + 8 >= V['ca']: t += d(1, 10) + 5
            pv -= t
            if pv <= 0: R['caiu'] = True; pv = 0; break
    R['pv'] = pv
    return R

def med(f, N):
    rs = [f() for _ in range(N)]
    o = {k: st.mean(x[k] for x in rs) for k in rs[0]}
    return o

if __name__ == '__main__':
    random.seed(5)
    out = {}
    for v in VAR:
        dpr = [round(med(lambda: luta(v, ca), 6000)['dano'] / 4, 1) for ca in CAS]
        sob = med(lambda: luta(v, 17, inc=1), 8000)
        hv = med(lambda: luta(v, 17, inc=1, heavy=True), 8000)
        out[v] = dict(dpr=dpr, cura=sob['cura'], custo=sob['custo'], pv_fim=sob['pv'], caiu=100 * sob['caiu'],
                      liq=(sob['cura'] - sob['custo']) / 4, stun=hv['stun'], tent=hv['tent'], dpr_hv=hv['dano'] / 4)
        print(v, out[v])
    import json; json.dump(out, open('kael11.json', 'w'), indent=1)
