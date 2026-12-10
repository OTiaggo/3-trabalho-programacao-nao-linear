"""Atualiza as tabelas do relatório UFC e compila o PDF a partir do LaTeX."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from rodar_experimentos import RAIZ

PENALIDADES = ('P2', 'P10', 'P50')
METODOS = (*PENALIDADES, 'LA', 'SLSQP')
PROBLEMAS = {
    'TP3': 'Tres',
    'TP14': 'Quatorze',
    'TP9': 'Nove',
    'TP16': 'Dezesseis',
}
PASTA_TEX = RAIZ/'documentacao'/'relatorio'
NOME_RELATORIO = 'relatorio_trabalho3'


def numero(valor, precisao=3):
    """Formata números em modo matemático, com vírgula decimal."""
    texto = f'{valor:.{precisao}g}'
    mantissa, separador, expoente = texto.partition('e')
    valor_tex = mantissa.replace('.', '{,}')
    if separador:
        valor_tex += rf'\times 10^{{{int(expoente)}}}'
    return '$' + valor_tex + '$'


def linha_tex(colunas):
    return ' & '.join(map(str, colunas)) + r' \\'


def comando_tex(nome, linhas):
    return '\n'.join([rf'\newcommand{{\{nome}}}{{%', *linhas, '}', ''])


def gerar_tabelas():
    pasta = RAIZ/'resultados'
    resumo = json.loads((pasta/'resumo.json').read_text(encoding='utf-8'))
    dados = json.loads((pasta/'trajetorias.json').read_text(encoding='utf-8'))
    matriz = {(r['problema'], r['partida'], r['metodo']): r for r in resumo}
    trajetorias = {(r['problema'], r['partida'], r['metodo']): r['trajetoria']
                   for r in dados['execucoes']}
    macros = ['% Gerado por codigo/preparar_entrega.py a partir de resultados/.']
    comparacao = []
    for problema, nome in PROBLEMAS.items():
        linhas = []
        for partida in ('A', 'B'):
            for metodo in METODOS:
                r = matriz[problema, partida, metodo]
                linhas.append(linha_tex([
                    partida, metodo, r['iteracoes'], r['avaliacoes_f'],
                    numero(r['f'], 8), numero(r['violacao']),
                    numero(r['estacionariedade']), numero(r['complementaridade']),
                ]))
        macros.append(comando_tex(f'linhasTP{nome}', linhas))
        iteracoes = [matriz[problema, 'A', metodo]['iteracoes'] for metodo in PENALIDADES]
        kappas = [
            max(linha['hessiana']['kappa'] for linha in trajetorias[problema, 'A', metodo]
                if 'kappa' in linha.get('hessiana', {}))
            for metodo in PENALIDADES
        ]
        comparacao.append(linha_tex([f'TP {problema[2:]}', *iteracoes, *map(numero, kappas)]))
    macros.append(comando_tex('linhasComparacao', comparacao))
    (PASTA_TEX/'tabelas_resultados.tex').write_text('\n'.join(macros), encoding='utf-8')


def compilar(executavel):
    pasta_tmp = RAIZ/'tmp'
    pasta_tmp.mkdir(exist_ok=True)
    destino = RAIZ/'output'/'pdf'/f'{NOME_RELATORIO}.pdf'
    destino.parent.mkdir(parents=True, exist_ok=True)
    fonte = f'{NOME_RELATORIO}.tex'
    with TemporaryDirectory(prefix='relatorio-', dir=pasta_tmp) as temporario:
        if Path(executavel).stem.lower().startswith('tectonic'):
            subprocess.run([executavel, '--outdir', temporario, fonte], cwd=PASTA_TEX, check=True)
        else:
            comando = [executavel, '-interaction=nonstopmode', '-halt-on-error',
                       f'-output-directory={temporario}', fonte]
            for _ in range(2):
                subprocess.run(comando, cwd=PASTA_TEX, check=True)
        shutil.copyfile(Path(temporario)/destino.name, destino)
    print(destino.relative_to(RAIZ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compilador', help='Caminho ou nome do executável Tectonic ou pdfLaTeX.')
    args = parser.parse_args()
    if args.compilador:
        arquivo = Path(args.compilador)
        executavel = str(arquivo.resolve()) if arquivo.is_file() else shutil.which(args.compilador)
    else:
        executavel = shutil.which('tectonic') or shutil.which('pdflatex')
    if executavel is None:
        parser.error('Instale Tectonic ou pdfLaTeX, ou passe o caminho com --compilador.')
    gerar_tabelas()
    compilar(executavel)


if __name__ == '__main__':
    main()
