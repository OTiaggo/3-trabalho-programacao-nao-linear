# Auditoria crítica de erros da IA

## E001 · Ajuste instável de multiplicadores no benchmark (P003)

Na primeira implementação da IA, o diagnóstico de estacionariedade do SLSQP chamava `lsq_linear` com TRF padrão para ajustar simultaneamente λ livre e η ≥ 0. Ao processar o primeiro callback do TP 16 A, em um ponto ainda muito inviável, essa combinação gerou um aviso de valor inválido em uma multiplicação interna. A estimativa de η ficou em 2,9995 × 10⁻¹⁵ e a medida de otimalidade interna do ajuste foi cerca de 0,0104.

O diagnóstico usa min ½‖aλ + bη − c‖², onde a e b são os gradientes das restrições e c = −∇f. Na fronteira η = 0, λ = (aᵀc)/(aᵀa). A derivada com respeito a η nessa solução é bᵀ(aλ − c) ≈ 3,4731 × 10¹², positiva, o que certifica o mínimo na fronteira η = 0 para esse ajuste convexo. A referência analítica para λ é aproximadamente −4,58338 × 10⁸.

A correção adotou BVLS para o sistema pequeno e denso, com verificação explícita do sucesso do ajuste. No mesmo ponto, a estimativa reproduziu λ com precisão relativa melhor que 10⁻¹⁴ e η foi exatamente zero, sem aviso. A correção altera o diagnóstico de multiplicadores e estacionariedade do benchmark. O SLSQP continua recebendo as mesmas funções, restrições e tolerâncias.

A prova e a reprodução estão em [E001.json](../../resultados/auditoria/E001.json) e em `verificar_e001`, no [script de verificação](../../codigo/verificar_entrega.py). O ajuste corrigido foi usado ao repetir todos os ensaios.
