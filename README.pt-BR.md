# Modelos abertos pequenos como agentes de programação: o que os move e o que não move

*Dois meses de medidas com o Gemma 4 (31B, 12B e E4B) resolvendo issues reais do GitHub offline: confiabilidade,
subagentes, LoRA, destilação e ruído de avaliação.*

Este repositório é um caderno de pesquisa transformado em material de referência. Entre outubro e dezembro de 2026
construímos e medimos cerca de 40 pacotes de agente para o **Gemma 4**. Cada pacote rodou em tarefas no estilo
SWE-bench: uma issue real, um sandbox sem internet e testes ocultos que decidem se o patch vale. O orçamento era de
cerca de 5 minutos e algumas dezenas de chamadas de ferramenta por tarefa, com contexto de 32 mil tokens e 4×L4.

A maior parte do que tentamos não mexeu na nota, e essa é a parte útil. Os resultados negativos estão medidos, os
poucos positivos estão explicados, e juntos apontam onde está a alavanca de verdade para agentes pequenos e abertos.

## Os achados

1. **Capacidade não é confiabilidade.** O mesmo agente resolve de 9 a 14 de 58 tarefas em execuções idênticas. Das 37
   tarefas de uma bancada fora do treino, só 6 são resolvidas sempre e 6 às vezes; 25 nunca são resolvidas.
2. **A derrota é decidida antes do turno em que acontece.** Reconstruímos token a token o contexto exato de 13 decisões
   de falha e sorteamos de novo. O modelo acertou 0 de 208 vezes a T 0,2 e 1 de 208 a T 1,0.
3. **Ver não é usar.** 93% das sessões perdedoras já tinham mostrado na tela as linhas exatas que o conserto oficial
   altera.
4. **Regra em texto é ignorada; estrutura é obedecida.** 71% das repetições depois de uma chamada recusada repetem a
   mesma chamada, apesar da regra contra isso. Já um subagente cujo único trabalho é um item faz esse item como
   primeira ação em 97–99% das vezes.
5. **Quem escreve a issue costuma errar o conserto.** A observação do sintoma bate com o código em todos os casos. Já a
   prescrição diverge do conserto real em 23 de 34 tarefas difíceis, contra 1 de 19 fáceis.
6. **LoRA com poucas centenas de trajetórias ensina estilo, não habilidade.** Cada adaptador moveu o comportamento-alvo
   e quebrou outro. O E4B destilado ficou 31% mais parecido com o professor e resolveu menos.
7. **O modelo de 4B não trava pensando; trava copiando.** Laços longos de raciocínio aparecem em 1% das falhas. Já
   cerca de um terço das falhas tem o mesmo `edit_file` falhando seguidas vezes.
8. **Meça o ruído antes de escolher.** Execuções idênticas variam ±0,028 num conjunto de tarefas e ±0,019 no outro. Um
   sinal indireto que correlacionava +0,91 com um conjunto correlacionou −0,59 com o outro.

O detalhe de cada achado está nos capítulos em `docs/` (em inglês), com método, números, limitações e figuras. O guia
prático para o próximo desafio está em [`docs/07-playbook.md`](docs/07-playbook.md).

Autor: Alberth Moreira. Textos, figuras e dados em CC BY 4.0; código e configurações em MIT.
