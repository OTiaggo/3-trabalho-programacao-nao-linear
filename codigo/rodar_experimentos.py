"""Executa a matriz prescrita e os pontos adicionais de robustez."""
import argparse
import csv
import hashlib
import json
import platform
from collections import Counter
from dataclasses import asdict
from pathlib import Path

import numpy as np
import scipy

from otimizacao import Parametros, atingiu_tolerancias, executar_externo, executar_slsqp
from problemas import PROBLEMAS

RAIZ = Path(__file__).resolve().parent.parent
CONFIGURACOES = {'P2': 2, 'P10': 10, 'P50': 50, 'LA': None, 'SLSQP': None}


def executar(p, partida, nome, cfg):
    x0 = p.pontos[partida]
    if nome == 'SLSQP':
        resultado = executar_slsqp(p, x0, cfg)
    else:
        resultado = executar_externo(p, x0, cfg, CONFIGURACOES[nome])
    resultado.update(problema=p.nome, grupo=p.grupo, partida=partida, metodo=nome,
                     tipo='principal' if partida in ('A', 'B') else 'extra')
    return resultado


def resumir(execucao, cfg):
    traj = execucao['trajetoria']
    ultimo = traj[-1]
    internos = [linha['interno'] for linha in traj if 'interno' in linha]
    contagem = Counter(i['status'] for i in internos)
    p = PROBLEMAS[execucao['problema']]
    f_ref = None if p.referencia is None else p.f(p.referencia)
    nativo = execucao.get('slsqp', {})
    linha = {k: execucao[k] for k in ('problema', 'grupo', 'partida', 'metodo', 'tipo', 'status')}
    return dict(linha, r_inicial=traj[0]['violacao'], x_final=ultimo['x'], f=ultimo['f'],
                violacao=ultimo['violacao'], estacionariedade=ultimo['estacionariedade'],
                complementaridade=ultimo['complementaridade'],
                viavel=ultimo['violacao'] <= cfg.tol_viabilidade,
                tolerancias=atingiu_tolerancias(ultimo, cfg),
                iteracoes=nativo.get('iteracoes', len(traj)-1),
                iteracoes_bfgs=None if nativo else sum(i['iteracoes'] for i in internos),
                avaliacoes_f=nativo.get('avaliacoes_f', sum(i['avaliacoes_f'] for i in internos)),
                avaliacoes_grad=nativo.get('avaliacoes_grad', sum(i['avaliacoes_grad'] for i in internos)),
                tentativas_nao_finitas=sum(i['tentativas_nao_finitas'] for i in internos),
                reinicios=sum(i['reinicios'] for i in internos),
                atualizacoes_omitidas=sum(i['atualizacoes_omitidas'] for i in internos),
                paradas_internas=dict(contagem), status_nativo=nativo.get('status'),
                f_referencia=f_ref, diferenca_f=None if f_ref is None else ultimo['f']-f_ref)


def escrever_json(caminho, dados):
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2, allow_nan=False)+'\n',
                       encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--problema', choices=PROBLEMAS)
    parser.add_argument('--partida', choices=('A', 'B', 'C', 'D'))
    parser.add_argument('--metodo', choices=CONFIGURACOES)
    parser.add_argument('--saida', type=Path)
    args = parser.parse_args()
    parcial = any((args.problema, args.partida, args.metodo))
    pasta = args.saida or (RAIZ/'resultados'/('consulta' if parcial else ''))
    pasta.mkdir(parents=True, exist_ok=True)
    cfg = Parametros()
    execucoes = [executar(p, partida, metodo, cfg)
                 for p in PROBLEMAS.values() if args.problema in (None, p.nome)
                 for partida in p.pontos if args.partida in (None, partida)
                 for metodo in CONFIGURACOES if args.metodo in (None, metodo)]
    if not execucoes:
        parser.error('O problema escolhido não possui a partida solicitada.')
    resumo = [resumir(e, cfg) for e in execucoes]
    arquivos = sorted((RAIZ/'codigo').glob('*.py'))
    metadados = {'parametros': asdict(cfg), 'python': platform.python_version(),
                 'numpy': np.__version__, 'scipy': scipy.__version__,
                 'configuracoes': list(CONFIGURACOES),
                 'hashes_codigo': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in arquivos}}
    escrever_json(pasta/'trajetorias.json', dict(metadados, execucoes=execucoes))
    escrever_json(pasta/'resumo.json', resumo)
    with (pasta/'resumo.csv').open('w', newline='', encoding='utf-8-sig') as arquivo:
        tabela = csv.DictWriter(arquivo, fieldnames=resumo[0].keys())
        tabela.writeheader()
        for linha in resumo:
            tabela.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v
                             for k, v in linha.items()})
    total = Counter(e['tipo'] for e in execucoes)
    print(f"Execuções principais: {total['principal']}. Extras: {total['extra']}.")


if __name__ == '__main__':
    main()
