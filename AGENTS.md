# AGENTS.md — Terceiro trabalho de Programação Não Linear

## 1. Contexto, fontes e estado do projeto

Este repositório reúne o **Terceiro Projeto Computacional — Métodos de otimização restrita**, da disciplina de Programação Não Linear do Bacharelado em Ciência de Dados da UFC, ministrada pelo professor Ricardo Coelho. Escreva o código comentado e a documentação em português do Brasil.

- **Modalidade:** graduação em dupla, com Tiago Oliveira Lima (564988) e Noberto Frota Oliveira Nogueira (568044).
- **Prazo:** quinta-feira, **10 de dezembro de 2026**. O enunciado não especifica horário, canal ou formato de envio.
- **Enunciado:** [PDF do terceiro projeto](<fontes/PNL_projeto_terceiro_20262 (1).pdf>). As pp. 1–2 definem o escopo e a carga, as pp. 3–5 descrevem os métodos, experimentos, gráficos e entregáveis, e as pp. 6–8 contêm as funções atribuídas e seus pontos iniciais.
- **Atribuição:** [saída do sorteio](fontes/atribuicoes/atribuicoes.txt). Use o resultado fornecido para as duas matrículas, sem repetir o sorteio. A linha sobre duas modelagens práticas pertence à saída do sorteio do primeiro projeto. Os entregáveis atuais são os da seção 6 do PDF.
- **Referência de organização:** o Trabalho 2 serviu de modelo para a estrutura de pastas e os registros de auditoria.

Os dois métodos próprios, o benchmark SLSQP e a validação estão implementados. A matriz de 40 ensaios principais e 25 adicionais foi executada. As trajetórias e a verificação estão em `resultados/` e o relatório com Manual de Uso, gráficos e auditoria em `output/pdf/relatorio_trabalho3.pdf`. A matriz CReDiT registra a divisão acordada: Tiago liderará os TPs 3 e 14 e Noberto liderará os TPs 9 e 16. A confirmação das tarefas efetivamente realizadas segue pendente. Atualize o andamento somente com evidências e mantenha os caminhos coerentes com o README e o Manual de Uso.

### Estrutura do repositório

Siga a organização do Trabalho 2 ao criar e atualizar os arquivos do Trabalho 3.

| Caminho | Finalidade |
|---|---|
| `codigo/` | Implementação dos métodos, execução dos experimentos e geração e verificação da entrega. |
| `documentacao/auditoria/` | Registros de prompts, erros e contribuições da IA. |
| `documentacao/relatorio/` | Fonte LaTeX do relatório e tabelas geradas a partir dos resultados. |
| `fontes/` | Enunciado do Trabalho 3 e materiais de referência efetivamente utilizados. |
| `fontes/atribuicoes/` | Arquivos originais com as atribuições da dupla. |
| `output/pdf/` | Relatório final em PDF. |
| `resultados/` | Trajetórias, métricas, tabelas, gráficos e evidências de validação das execuções. |
| Raiz do repositório | `AGENTS.md`, `README.md`, arquivo de dependências da implementação e notebook, caso adotado. |

Use `.venv/` para o ambiente virtual e `tmp/` para arquivos temporários quando forem necessários. Execute os comandos documentados a partir da raiz do repositório.

## 2. Problemas atribuídos

Trabalhe com a convenção de minimização, $h_j(x)=0$ para igualdades e $g_i(x)\leq 0$ para desigualdades. Use a seção 7 do PDF atual para fórmulas, restrições e pontos iniciais. Na tabela, o ponto e vírgula separa coordenadas.

| Problema | Grupo | Dimensão | Ponto A | Ponto B do catálogo | Página |
|---|---|---:|---|---|---:|
| TP 3 | G1, igualdades | 3 | (1; 1; 1) | (−1; −1; −1) | 6 |
| TP 14 | G2, desigualdades | 2 | (0,5; 0,5) | (2,5; 2,5) | 7 |
| TP 9 | G2, desigualdades | 2 | (−1,2; 1) | (1,2; −1) | 7 |
| TP 16 | G3, mistas | 4 | (3; −1; 0; 1) | (−3; 1; 0; −1) | 8 |

### TP 3 (G1)

$$f_3(x)=x_1^2+2x_2^2+3x_3^2-2x_1x_2.$$

$$h_1(x)=x_1+x_2+x_3-3=0,\qquad h_2(x)=x_1-x_2=0.$$

O ponto A já é viável. A redução a uma variável usando as duas igualdades oferece uma referência analítica para validar as soluções numéricas e comparar as partidas A e B.

### TP 14 (G2)

$$f_{14}(x)=0{,}1\left[12+x_1^2+\frac{1+x_2^2}{2x_1}+\frac{x_1^2x_2^2+100}{x_1^4x_2^4}\right].$$

$$g_1(x)=x_1^2+x_2^2-2\leq0,\qquad g_2(x)=0{,}2-x_1\leq0.$$

A transcrição segue o denominador $2x_1$ impresso na p. 7. O domínio exclui $x_1=0$ e $x_2=0$. Verifique domínio e viabilidade separadamente, inclusive em pontos de tentativa da minimização interna. Preserve esse objetivo ao documentar qualquer tratamento numérico de avaliações singulares.

**Divergência no ponto B.** A regra geral pede $B=-A$, mas o catálogo escreve $(2{,}5;2{,}5)$ e o qualifica como “positivo viável”. Nesse ponto, $g_1(B)=10{,}5>0$. A matriz principal usa o ponto B específico da p. 7 e registra a inviabilidade inicial. O reflexo $(-0{,}5;-0{,}5)$ foi testado como partida adicional D. Uma orientação posterior do professor prevalece sobre essa leitura.

### TP 9 (G2)

$$f_9(x)=1000(x_2-x_1^2)^2+(1-x_1)^2.$$

$$g_1(x)=x_1^2+x_2^2-1\leq0,\qquad g_2(x)=x_1^2-x_2\leq0.$$

Use o coeficiente $1000$ da p. 7 ao conferir fórmulas e testar derivadas. Examine o vale estreito e as restrições ativas nas soluções obtidas a partir de A e B.

### TP 16 (G3)

$$f_{16}(x)=(x_1+10x_2)^2+5(x_3-x_4)^2+(x_2-2x_3)^4+10(x_1-x_4)^4.$$

$$h_1(x)=x_1+2x_2+3x_3+4x_4-2=0,\qquad g_1(x)=x_1^2+x_2^2-1\leq0.$$

Avalie viabilidade de igualdade e desigualdade, atividade de $g_1$ e condicionamento em dimensão quatro. Compare os pontos completos ao interpretar trajetórias projetadas.

## 3. Métodos e matriz de experimentos

Para cada problema, execute as cinco configurações abaixo de forma independente a partir de A e B. A leitura adotada da tabela da p. 2 e das seções 4–6 produz **4 problemas × 2 pontos × 5 configurações = 40 experimentos principais**.

| Configuração | Execuções nos quatro problemas |
|---|---:|
| Penalidade quadrática exterior, crescimento lento ($\gamma=2$) | 8 |
| Penalidade quadrática exterior, crescimento médio ($\gamma=10$) | 8 |
| Penalidade quadrática exterior, crescimento rápido ($\gamma=50$) | 8 |
| Lagrangeano aumentado | 8 |
| Solver profissional de otimização restrita | 8 |

O estudo das três taxas parte de A conforme a seção 5.2 e se estende a B para a comparação de robustez dos 40 ensaios. A nota de dimensionamento da p. 2 menciona três métodos irrestritos sorteados, enquanto a seção 4 especifica os dois métodos restritos e o solver profissional, e a observação da própria p. 2 permite BFGS ou uma rotina nativa como resolvedor interno. Adote as cinco configurações acima para a matriz principal e registre essa leitura no relatório. Identifique testes de outros pontos ou resolvedores internos como adicionais. Mantenha os mesmos pontos prescritos e condições comparáveis entre configurações. Use o ponto da iteração externa anterior para iniciar o subproblema seguinte da mesma execução.

**Reuso dos projetos anteriores.** A atribuição lista **Seção Áurea, Falsa Posição e condições de Goldstein**. O modelo também registra BFGS e Fletcher–Reeves no segundo projeto. Localize e confira as rotinas antes de declarar reuso. A p. 2 permite adotar o BFGS do Projeto 2 ou uma rotina nativa de minimização irrestrita, como BFGS do SciPy, para os subproblemas. A seção 6 pede código que aproveite as buscas e os métodos anteriores. Registre no Manual de Uso qual resolvedor e busca foram efetivamente usados e por quê. Use um resolvedor interno comum nos métodos próprios para facilitar a comparação, salvo justificativa documentada.

### Penalidade quadrática exterior

$$P(x;\mu_k)=f(x)+\frac{\mu_k}{2}\left(\sum_j h_j(x)^2+\sum_i\max(0,g_i(x))^2\right).$$

Em cada regime, inicie com $\mu_0=1$ e obtenha $x_{k+1}$ minimizando aproximadamente $P(\cdot;\mu_k)$. Para a próxima iteração externa, aplique $\mu_{k+1}=\gamma\mu_k$. Para avaliar a estacionariedade do Lagrangeano ordinário no ponto recém-calculado, use os estimadores $\lambda_j=\mu_k h_j(x_{k+1})$ e $\eta_i=\mu_k\max(0,g_i(x_{k+1}))$. A letra $\eta$ designa os multiplicadores de desigualdade neste arquivo para distingui-los do peso $\mu_k$.

### Lagrangeano aumentado

$$L_A(x,\lambda^k,\eta^k;\rho_k)= f(x)+\sum_j\lambda_j^k h_j(x)+\frac{\rho_k}{2}\sum_j h_j(x)^2+\frac{1}{2\rho_k}\sum_i\left[\max(0,\eta_i^k+\rho_k g_i(x))^2-(\eta_i^k)^2\right].$$

Resolva aproximadamente o subproblema em $x$ com $\lambda^k$, $\eta^k$ e $\rho_k>0$ fixos. Em seguida, atualize os multiplicadores no novo ponto:

$$\lambda_j^{k+1}=\lambda_j^k+\rho_k h_j(x_{k+1}),\qquad \eta_i^{k+1}=\max(0,\eta_i^k+\rho_k g_i(x_{k+1})).$$

**Divergência na atualização de $\rho$.** A p. 3 escreve “não reduzir em pelo menos 25%”, mas a desigualdade impressa é $r(x_{k+1})>0{,}25r(x_k)$, correspondente a uma redução inferior a 75%. Adote provisoriamente a desigualdade explícita. Quando ela ocorrer, faça $\rho_{k+1}=10\rho_k$. Nos demais casos, mantenha $\rho_{k+1}=\rho_k$. Declare a leitura, a inicialização dos multiplicadores e o $\rho_0$ efetivamente adotado. Uma orientação posterior do professor prevalece sobre essa leitura.

### Solver profissional

Use uma rotina de otimização **restrita** da linguagem escolhida, como `SLSQP` ou `trust-constr` do SciPy se o projeto adotar Python. Passe as restrições diretamente no formato e no sinal exigidos pela API. Use os mesmos problemas, objetivos, restrições e pontos A/B. Registre configuração, tolerâncias, status nativo, avaliações e trajetória disponível. Documente a forma de obter ou estimar os multiplicadores para comparar a estacionariedade e indique quando essa métrica estiver indisponível. O benchmark é uma referência numérica local.

## 4. Parada, validação e registro das execuções

$$r(x)=\max\left(\{0\}\cup\{|h_j(x)|\}_j\cup\{\max(0,g_i(x))\}_i\right).$$

O máximo inclui zero para acomodar grupos sem igualdades ou sem desigualdades. Use o Lagrangeano ordinário $L(x,\lambda,\eta)=f(x)+\sum_j\lambda_j h_j(x)+\sum_i\eta_i g_i(x)$ para verificar a norma do gradiente em $x$.

- Nos dois métodos próprios, verifique conjuntamente $r(x_k)\leq10^{-5}$ e $\|\nabla_x L(x_k,\lambda^k,\eta^k)\|\leq10^{-4}$. Declare a norma adotada. Use **35 iterações externas** como limite e registre quando o limite for atingido sem satisfazer os dois critérios. No solver profissional, preserve a parada nativa e verifique os resíduos no resultado.
- Preserve $x_0$ e a sequência completa de iterações externas, incluindo objetivo original, resíduos, multiplicadores, peso usado no subproblema, custo interno quando disponível e motivo de parada. Registre falhas do resolvedor, valores não finitos, avaliações fora do domínio e métricas indisponíveis. Identifique a iteração, o ponto e o peso usados nas métricas da Hessiana.
- Confira derivadas do objetivo e das restrições com cálculo analítico e diferenças finitas em pontos regulares. Verifique o sinal das desigualdades, viabilidade inicial e final, estacionariedade e complementaridade com os multiplicadores quando disponíveis. Use referências analíticas onde forem viáveis e discuta discrepâncias com o solver profissional.
- Compare os resultados por problema e ponto inicial. Relacione as taxas de crescimento ao custo interno, à viabilidade, ao condicionamento e à qualidade da solução. Trate as faixas de iterações e os efeitos visuais descritos no enunciado como expectativas a confrontar com os dados.

## 5. Gráficos obrigatórios

1. **G.1 — Trajetórias em plano 2D.** Sobreponha os pontos externos dos três regimes de penalidade a curvas de nível de $f$ e às fronteiras das restrições. Identifique o ponto de partida, a ordem dos pontos e as taxas. Para TP 3 e TP 16, documente o plano escolhido, as coordenadas projetadas e os valores fixados nos cortes usados para desenhar as curvas. Explique a limitação de interpretar pontos projetados sobre fronteiras de um corte.
2. **G.2 — Decaimento da violação.** Mostre $r(x_k)$ em escala logarítmica, ou $\log_{10}r(x_k)$ em escala linear, em função da iteração externa para as três taxas. Identifique a tolerância e explicite a representação visual de zeros, preservando os valores originais nas tabelas.
3. **G.3 — Condicionamento espectral.** Mostre $\kappa(\nabla_x^2P(x_k;\mu_k))$ em escala logarítmica em função da iteração externa para as três taxas. A razão $\lambda_{\max}/\lambda_{\min}$ do PDF aplica-se quando a Hessiana é definida positiva. Identifique casos singulares, indefinidos ou sem Hessiana clássica, inclusive nas transições da penalização de desigualdade. Se usar valores singulares para complementar a análise, indique essa convenção.

## 6. Entregáveis e rastreabilidade

1. **Relatório de experimentos.** Descreva os problemas, métodos, parâmetros e decisões de interpretação. Analise as sequências e resultados para as duas partidas, inclua os gráficos G.1–G.3 e compare os métodos próprios com o solver profissional. Inclua no próprio relatório o **Manual de Uso** com dependências, comandos, entrada de dados, parâmetros e leitura dos resultados e status.
2. **Código-fonte comentado.** Entregue as implementações dos dois laços externos, as rotinas utilizadas na comparação e os meios de reproduzir a matriz e os gráficos. Verifique a execução a partir da raiz e a correspondência entre as saídas e as tabelas do relatório.
3. **Matriz de contribuições CReDiT no relatório.** Registre os papéis e tarefas efetivamente realizados por cada integrante. Cada integrante deve liderar a formulação e os testes de pelo menos um dos quatro problemas. Use a divisão acordada ao conferir as contribuições no encerramento. Registre o apoio da IA no apêndice de auditoria.
4. **Apêndice de auditoria de IA no relatório.** Inclua o resumo dos principais prompts e pelo menos um erro real de formulação, derivada ou implementação produzido pela IA neste projeto. Explique como a equipe detectou o erro, como o corrigiu analiticamente e qual evidência verificou a correção.

Durante o desenvolvimento, atualize os registros abaixo, seguindo a prática do modelo.

| Caminho | Conteúdo |
|---|---|
| `documentacao/auditoria/resumo de prompts.md` | Pedido literal ou resumo identificado, data quando conhecida, finalidade, arquivos afetados e verificação. |
| `documentacao/auditoria/auditoria critica de erros.md` | Erro real, prompt relacionado, diagnóstico, correção fundamentada e resultado da verificação. |
| `documentacao/auditoria/no que a IA ajudou.md` | Apoio efetivo da IA e conferências feitas pela equipe. |

Registre somente prompts, erros e contribuições reais deste projeto. Mantenha o item de auditoria pendente até que exista um erro elegível documentado. Confira a legibilidade das tabelas, fórmulas e gráficos na versão final do relatório.
