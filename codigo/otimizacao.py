"""Penalidade exterior, Lagrangeano aumentado e referência SLSQP."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import lsq_linear, minimize

from irrestrito import minimizar


@dataclass(frozen=True)
class Parametros:
    tol_viabilidade: float = 1e-5
    tol_estacionariedade: float = 1e-4
    tol_interna: float = 5e-5
    limite_externo: int = 35
    limite_interno: int = 500
    rho_inicial: float = 1.
    fator_aumento_rho: float = 10.
    fracao_residual: float = .25
    tol_slsqp: float = 1e-12
    limite_slsqp: int = 1000


def violacao(h, g):
    return float(max(0., np.max(np.abs(h), initial=0.), np.max(g, initial=0.)))


def metricas(p, x, lam, eta):
    h, g = p.avaliar_restricoes(x)
    jh, jg = p.jacobianas(x)
    return {'x': x.tolist(), 'f': float(p.f(x)), 'h': h.tolist(), 'g': g.tolist(),
            'violacao': violacao(h, g), 'lambda': lam.tolist(), 'eta': eta.tolist(),
            'estacionariedade': float(np.linalg.norm(p.grad(x)+jh.T@lam+jg.T@eta)),
            'complementaridade': float(np.max(np.abs(eta*g), initial=0.))}


def atingiu_tolerancias(linha, cfg):
    return (linha['violacao'] <= cfg.tol_viabilidade
            and linha['estacionariedade'] <= cfg.tol_estacionariedade)


def subproblema(p, peso, lam, eta):
    """A penalidade exterior é o caso com multiplicadores fixados em zero."""
    def valor(x):
        h, g = p.avaliar_restricoes(x)
        proj = np.maximum(0., eta+peso*g)
        return p.f(x)+lam@h+peso*(h@h)/2+((proj-eta)@(proj+eta))/(2*peso)

    def gradiente(x):
        h, g = p.avaliar_restricoes(x)
        jh, jg = p.jacobianas(x)
        return p.grad(x)+jh.T@(lam+peso*h)+jg.T@np.maximum(0., eta+peso*g)

    return valor, gradiente


def hessiana_penalidade(p, x, peso):
    """Hessiana clássica por regiões; None em uma transição ativa."""
    h, g = p.avaliar_restricoes(x)
    jh, jg = p.jacobianas(x)
    if np.any((g == 0.) & np.any(jg != 0., axis=1)):
        return None
    ativa = g > 0.
    H = p.hess(x) + peso*(jh.T@jh+jg[ativa].T@jg[ativa])
    for coeficiente, r in zip(h, p.iguais):
        H += peso*coeficiente*r.hess
    for coeficiente, r in zip(np.maximum(0., g), p.desiguais):
        H += peso*coeficiente*r.hess
    return H


def espectro(p, x, peso):
    H = hessiana_penalidade(p, x, peso)
    if H is None:
        return {'estado': 'transicao_sem_hessiana'}
    if not np.isfinite(H).all():
        return {'estado': 'hessiana_nao_finita'}
    valores = np.linalg.eigvalsh(H)
    minimo, maximo = float(valores[0]), float(valores[-1])
    absolutos = np.abs(valores)
    faixa = float(absolutos.max())
    corte = np.finfo(float).eps*len(x)*faixa
    dados = {'lambda_min': minimo, 'lambda_max': maximo, 'peso': peso}
    if absolutos.min() <= corte:
        return dict(dados, estado='numericamente_singular')
    if minimo < 0.:
        estado = 'indefinida' if maximo > 0. else 'negativa_definida'
        return dict(dados, estado=estado, kappa_singular=float(faixa/absolutos.min()))
    return dict(dados, estado='positiva_definida', kappa=maximo/minimo)


def executar_externo(p, x0, cfg, gamma=None):
    """gamma definido seleciona a penalidade; gamma=None seleciona o LA."""
    x = np.array(x0, dtype=float)
    lam = np.zeros(len(p.iguais))
    eta = np.zeros(len(p.desiguais))
    peso = cfg.rho_inicial if gamma is None else 1.
    traj = [dict(metricas(p, x, lam, eta), k=0)]
    status = 'limite_externo'
    for k in range(cfg.limite_externo):
        if atingiu_tolerancias(traj[-1], cfg):
            status = 'tolerancias'
            break
        base_lam = lam if gamma is None else np.zeros_like(lam)
        base_eta = eta if gamma is None else np.zeros_like(eta)
        if gamma is not None:
            traj[-1]['hessiana'] = espectro(p, x, peso)
        f, grad = subproblema(p, peso, base_lam, base_eta)
        x, interno = minimizar(f, grad, x, cfg.tol_interna, cfg.limite_interno)
        h, g = p.avaliar_restricoes(x)
        lam = base_lam+peso*h
        eta = np.maximum(0., base_eta+peso*g)
        linha = dict(metricas(p, x, lam, eta), k=k+1, peso_usado=peso, interno=interno)
        traj.append(linha)
        if atingiu_tolerancias(linha, cfg):
            status = 'tolerancias'
            break
        if gamma is not None:
            peso *= gamma
        elif linha['violacao'] > cfg.fracao_residual*traj[-2]['violacao']:
            peso *= cfg.fator_aumento_rho
    return {'status': status, 'trajetoria': traj}


def estimar_multiplicadores(p, x, tolerancia_ativa):
    """Ajuste de estacionariedade com eta >= 0 e eta=0 nas folgas."""
    _, g = p.avaliar_restricoes(x)
    jh, jg = p.jacobianas(x)
    ativa = g >= -tolerancia_ativa
    matriz = np.vstack([jh, jg[ativa]]).T
    eta = np.zeros(len(g))
    if matriz.shape[1] == 0:
        return np.zeros(len(jh)), eta
    limite = np.r_[np.full(len(jh), -np.inf), np.zeros(ativa.sum())]
    # BVLS trata diretamente o conjunto ativo neste sistema denso e pequeno.
    ajuste = lsq_linear(matriz, -p.grad(x), bounds=(limite, np.inf), method='bvls')
    if not ajuste.success:
        raise RuntimeError(f'Ajuste de multiplicadores falhou: {ajuste.message}')
    eta[ativa] = ajuste.x[len(jh):]
    return ajuste.x[:len(jh)], eta


def executar_slsqp(p, x0, cfg):
    def registrar(x):
        lam, eta = estimar_multiplicadores(p, x, cfg.tol_viabilidade)
        traj.append(dict(metricas(p, x, lam, eta), k=len(traj)))

    x = np.array(x0, dtype=float)
    traj = []
    registrar(x)
    restricoes = []
    if p.iguais:
        restricoes.append({'type': 'eq', 'fun': lambda z: p.avaliar_restricoes(z)[0],
                           'jac': lambda z: p.jacobianas(z)[0]})
    if p.desiguais:
        restricoes.append({'type': 'ineq', 'fun': lambda z: -p.avaliar_restricoes(z)[1],
                           'jac': lambda z: -p.jacobianas(z)[1]})
    resultado = minimize(p.f, x, jac=p.grad, method='SLSQP', constraints=restricoes,
                         callback=registrar,
                         options={'ftol': cfg.tol_slsqp, 'maxiter': cfg.limite_slsqp})
    if not np.array_equal(resultado.x, traj[-1]['x']):
        registrar(resultado.x)
    return {'status': 'sucesso_slsqp' if resultado.success else 'falha_slsqp',
            'slsqp': {'status': int(resultado.status), 'mensagem': str(resultado.message),
                      'iteracoes': int(resultado.nit), 'avaliacoes_f': int(resultado.nfev),
                      'avaliacoes_grad': int(resultado.njev)},
            'trajetoria': traj}
