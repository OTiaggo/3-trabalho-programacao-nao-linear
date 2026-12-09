"""Confere derivadas, fórmulas, resultados gravados e a correção auditada."""
import ast
import json
import warnings
from itertools import product

import numpy as np
from scipy.optimize import lsq_linear

from otimizacao import (
    Parametros, atingiu_tolerancias, estimar_multiplicadores, espectro,
    hessiana_penalidade, metricas, subproblema,
)
from problemas import PROBLEMAS
from rodar_experimentos import CONFIGURACOES, RAIZ, resumir, escrever_json


def jac_central(f, x):
    passos = np.eye(len(x))*1e-6
    return np.stack([(f(x+s)-f(x-s))/(2e-6) for s in passos], axis=-1)


def verificar_derivadas():
    pontos = {'TP3': (1.4, -.5, .75), 'TP9': (.8, -.4),
              'TP14': (.78, -1.3), 'TP16': (1.3, .5, -.7, .3)}
    erros = {}
    for p in PROBLEMAS.values():
        x = np.array(pontos[p.nome])
        h, g = p.avaliar_restricoes(x)
        lam, eta = np.full(len(h), .4), np.full(len(g), .2)
        valor, grad = subproblema(p, 3., lam, eta)
        f_pen, grad_pen = subproblema(p, 3., np.zeros(len(h)), np.zeros(len(g)))
        np.testing.assert_allclose(f_pen(x), p.f(x)+1.5*(h@h+np.maximum(0., g)@np.maximum(0., g)))
        pares = {'grad_f': (p.grad(x), jac_central(p.f, x)),
                 'hess_f': (p.hess(x), jac_central(p.grad, x)),
                 'grad_LA': (grad(x), jac_central(valor, x)),
                 'hess_P': (hessiana_penalidade(p, x, 3.), jac_central(grad_pen, x))}
        for nome, esperado, aproximado in zip(('jac_h', 'jac_g'), p.jacobianas(x),
                (jac_central(lambda z: p.avaliar_restricoes(z)[i], x) for i in (0, 1))):
            pares[nome] = esperado, aproximado
        for analitico, numerico in pares.values():
            np.testing.assert_allclose(analitico, numerico, rtol=2e-6, atol=2e-6)
        erros[p.nome] = {m: float(np.max(np.abs(a-b), initial=0.)) for m, (a, b) in pares.items()}
    assert np.isclose(PROBLEMAS['TP14'].f(np.array([1., 1.])), 11.5)
    assert not np.isfinite(PROBLEMAS['TP14'].f(np.array([0., 1.])))
    assert espectro(PROBLEMAS['TP9'], np.zeros(2), 1.)['estado'] == 'transicao_sem_hessiana'
    return erros


def verificar_e001():
    """Reprodução do callback SLSQP do TP16 A e confronto com a solução analítica."""
    p = PROBLEMAS['TP16']
    x = np.array([-344.0333333333332, 60.93333333333328, -121.09999999999997, 146.8666666666666])
    jh, jg = p.jacobianas(x)
    A = np.vstack([jh, jg]).T
    b = -p.grad(x)
    limites = ([-np.inf, 0.], np.inf)
    with warnings.catch_warnings(record=True) as avisos_antes:
        warnings.simplefilter('always')
        antes = lsq_linear(A, b, bounds=limites)
    with warnings.catch_warnings(record=True) as avisos_depois:
        warnings.simplefilter('always')
        lam, eta = estimar_multiplicadores(p, x, 1e-5)
    esperado = float(A[:, 0]@b/(A[:, 0]@A[:, 0]))
    derivada_eta = float(A[:, 1]@(A[:, 0]*esperado-b))
    assert derivada_eta > 0. and not avisos_depois
    np.testing.assert_allclose(lam, [esperado], rtol=1e-14)
    np.testing.assert_array_equal(eta, [0.])
    return {'x_callback': x.tolist(), 'derivada_no_limite_eta': derivada_eta,
            'solucao_analitica': [esperado, 0.],
            'antes': {'estimativa': antes.x.tolist(), 'otimalidade_trf': float(antes.optimality),
                      'avisos': [str(a.message) for a in avisos_antes]},
            'depois': {'estimativa': [*lam.tolist(), *eta.tolist()],
                       'avisos': [str(a.message) for a in avisos_depois]}}


def verificar_resultados(pasta, cfg):
    dados = json.loads((pasta/'trajetorias.json').read_text(encoding='utf-8'))
    resumo = json.loads((pasta/'resumo.json').read_text(encoding='utf-8'))
    matriz = dados['execucoes']
    chaves = [(e['problema'], e['partida'], e['metodo']) for e in matriz]
    esperadas = {(p.nome, partida, m) for p in PROBLEMAS.values()
                 for partida, m in product(p.pontos, CONFIGURACOES)}
    assert len(chaves) == len(set(chaves)) and set(chaves) == esperadas
    assert sum(e['tipo'] == 'principal' for e in matriz) == 40
    for e, r in zip(matriz, resumo, strict=True):
        assert resumir(e, cfg) == r
        p = PROBLEMAS[e['problema']]
        traj = e['trajetoria']
        np.testing.assert_array_equal(traj[0]['x'], p.pontos[e['partida']])
        for k, linha in enumerate(traj):
            assert linha['k'] == k
            x, lam, eta = (np.array(linha[nome]) for nome in ('x', 'lambda', 'eta'))
            atual = metricas(p, x, lam, eta)
            for nome in ('f', 'violacao', 'estacionariedade', 'complementaridade'):
                np.testing.assert_allclose(atual[nome], linha[nome], atol=1e-12)
            assert np.all(eta >= 0.)
            if k and e['metodo'] != 'SLSQP':
                base = traj[k-1]
                h, g = p.avaliar_restricoes(x)
                peso = linha['peso_usado']
                la = e['metodo'] == 'LA'
                np.testing.assert_allclose(lam, (np.array(base['lambda']) if la else 0.)+peso*h)
                np.testing.assert_allclose(eta, np.maximum(0., (np.array(base['eta']) if la else 0.)+peso*g))
                if k == 1:
                    assert peso == 1.
                elif la:
                    anterior = traj[k-2]['violacao']
                    fator = 10 if base['violacao'] > .25*anterior else 1
                    assert peso == fator*base['peso_usado']
                else:
                    assert peso == CONFIGURACOES[e['metodo']]*base['peso_usado']
        if e['metodo'] != 'SLSQP':
            assert len(traj)-1 <= cfg.limite_externo
            assert (e['status'] == 'tolerancias') == atingiu_tolerancias(traj[-1], cfg)
        elif p.referencia is not None and e['status'] == 'sucesso_slsqp':
            np.testing.assert_allclose(traj[-1]['x'], p.referencia, atol=1e-5)
    return {'execucoes': len(matriz), 'principais': 40, 'extras': len(matriz)-40}


def main():
    pasta = RAIZ/'resultados'
    fonte = ast.parse((RAIZ/'fontes/goldstein_original.py.txt').read_text(encoding='utf-8'))
    rotina = ast.parse((RAIZ/'codigo/busca_linear.py').read_text(encoding='utf-8'))
    goldstein = next(n for n in rotina.body if isinstance(n, ast.FunctionDef) and n.name == 'goldstein')
    assert ast.dump(fonte.body[0]) == ast.dump(goldstein)
    relatorio = {'goldstein_ast_identica': True, 'erros_diferencas_finitas': verificar_derivadas(),
                 **verificar_resultados(pasta, Parametros())}
    e001 = verificar_e001()
    pasta_auditoria = pasta/'auditoria'
    pasta_auditoria.mkdir(exist_ok=True)
    escrever_json(pasta_auditoria/'E001.json', e001)
    escrever_json(pasta/'verificacao.json', relatorio)
    print('Verificação concluída: derivadas, matriz, resíduos, reuso e E001.')


if __name__ == '__main__':
    main()
