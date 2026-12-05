# Olho Verde — Resumo do estudo ampliado (TCC)

Este arquivo **substitui os resultados do conjunto de 17 imagens** (`avaliacao/RESUMO_AVALIACAO.md`), exceto o teste de repetição, que continua com aquele conjunto preliminar. Todos os números vêm de `resultados.csv` e `referencia.csv`, gerados pelos scripts `baixar_imagens.py`, `experimento.py` e `tabelas.py` do backend.

## O que mudou em relação ao conjunto preliminar

- Conjunto passou de 17 para **90 imagens**, de duas bases públicas (PlantVillage e PlantDoc).
- Percentuais com uma casa decimal.
- Rótulos de referência definidos **antes** de qualquer chamada às APIs (classe da base de origem).
- Imagens sorteadas dentro de cada classe com semente fixa (2026).
- As 4 fotos próprias **não** entram neste conjunto (só no preliminar).
- **Filtro de espécie mudou**: antes, aceitava só se a 1ª sugestão do Pl@ntNet fosse *Capsicum*; agora, aceita se *Capsicum* estiver entre as 4 primeiras sugestões. Quando não é a 1ª, a sugestão de *Capsicum* é mostrada como a espécie identificada.
- **Conclusão do diagnóstico mudou**: no preliminar, "o serviço sempre errou pelo lado da cautela". No ampliado isso deixou de valer (1 doente classificada como sadia e 7 sadias como doentes). Revisar introdução, considerações finais e resumo se repetirem a conclusão antiga.

---

# Parte 1 — Tabelas

## Tabela por origem

| Origem | Imagens | Espécie na 1ª sugestão | Espécie entre as 4 primeiras | Diagnóstico correto |
|---|---|---|---|---|
| Base pública (laboratório) | 40 | 35/40 (87,5%) | 38/40 (95,0%) | 24/40 (60,0%) |
| Base pública (ambiente real) | 50 | 39/50 (78,0%) | 47/50 (94,0%) | 27/40 (67,5%) |
| Total | 90 | 74/90 (82,2%) | 85/90 (94,4%) | 51/80 (63,8%) |

Na PlantDoc, o diagnóstico tem denominador 40 porque as 10 plantas de outros gêneros não são diagnosticadas.

## Tabela 3 — Matriz de confusão do diagnóstico de sanidade

| Estado de referência | Sadia (> 75%) | Indefinida (> 50% e ≤ 75%) | Doente (≤ 50% e doença > 20%) | Fora das categorias | Recusada pelo filtro | Total |
|---|---|---|---|---|---|---|
| Sadia | 15 | 10 | 7 | 6 | 2 | 40 |
| Com sintomas | 1 | 0 | 36 | 1 | 2 | 40 |

As duas colunas da direita precisam constar, senão as linhas não somam 40.

## Filtro de espécie

| | Resultado |
|---|---|
| Pimentas aceitas | 76/80 (95,0%) |
| Outras plantas recusadas | 10/10 (100,0%) |
| (Regra antiga, só 1ª sugestão: pimentas aceitas) | 70/80 (87,5%) |

## Tempo de resposta (s)

| Etapa | n | Mediana | Média | Mínimo | Máximo |
|---|---|---|---|---|---|
| Pl@ntNet | 90 | 1,47 | 1,67 | 1,03 | 3,70 |
| Kindwise | 76 | 1,83 | 2,10 | 1,61 | 3,95 |
| Análise completa (Pl@ntNet + Kindwise) | 76 | 3,21 | 3,70 | 2,67 | 7,19 |

Medido no script de avaliação, de um PC, do envio da requisição até a resposta de cada API (não inclui envio do celular nem exibição no app).

## Teste de repetição (conjunto preliminar de 17 imagens)

| Item comparado | Idêntico nas 3 rodadas |
|---|---|
| Espécie na 1ª sugestão | 17/17 |
| Confiança do Pl@ntNet | 16/17 (única variação: 0,1 p.p.) |
| Sanidade da Kindwise | 15/15 |
| Doença principal | 15/15 |
| Classificação | 15/15 |

---

# Parte 2 — Parágrafos redigidos

## Conjunto de imagens (método)

> O conjunto de avaliação reuniu 90 imagens de duas bases públicas: 40 da PlantVillage (Mohanty; Hughes; Salathé, 2016), fotografadas em laboratório, com folhas isoladas sobre fundo neutro, e 50 da PlantDoc (Singh et al., 2020), compostas de imagens de ambiente real coletadas da internet. Das imagens de pimenta (*Capsicum annuum*), 40 eram de plantas sadias e 40 de plantas com sintomas visíveis, divididas igualmente entre as duas bases (20 por grupo em cada uma). As 10 imagens restantes, da PlantDoc, eram de plantas de outros gêneros (batata, cereja, framboesa, maçã, milho, mirtilo, pêssego, soja, tomate e uva) e serviram para verificar a recusa de espécies que não são pimenta. As imagens foram sorteadas dentro de cada classe com semente fixa, o que permite reproduzir a seleção, e as imagens usadas em testes preliminares foram excluídas do sorteio.

## Rótulos de referência (método)

> O rótulo de referência de cada imagem (espécie e estado sanitário) foi o da classe correspondente na base de origem e foi registrado em planilha antes de qualquer envio às APIs, com identificador, origem, fonte, rótulo de referência e condição de captura. Embora o sorteio dentro de cada classe evite a escolha manual das imagens, as bases foram escolhidas por conveniência, e o conjunto não representa uma população maior de imagens (Stratton, 2023): ele descreve o comportamento do protótipo nessas imagens, e não a exatidão geral dos serviços.

## Filtro de espécie (método)

> No protótipo, a imagem só é encaminhada ao diagnóstico quando o gênero *Capsicum* aparece entre as quatro primeiras sugestões do Pl@ntNet; caso contrário, o aplicativo recusa a imagem e informa que a planta não parece ser uma pimenta. Quando a sugestão de *Capsicum* não é a primeira, ela é apresentada ao usuário como a espécie identificada.

## Regras de acerto (método)

> No diagnóstico, as regras de acerto dependeram do estado de referência da planta. Para plantas sadias, contou-se acerto quando a probabilidade de sanidade devolvida foi superior a 75%. Para plantas com sintomas visíveis, contou-se acerto quando a probabilidade de sanidade foi de no máximo 50% e a probabilidade de ao menos uma doença foi superior a 20%. Respostas com sanidade acima de 50% e até 75% foram contadas como indefinidas, por indicarem baixa confiança do modelo; respostas com sanidade de no máximo 50% sem doença acima de 20% foram contadas como fora das categorias; e imagens de pimenta recusadas pelo filtro de espécie, que não chegam ao diagnóstico, foram contadas como erro. O critério avalia a detecção de anomalia, e não a correspondência entre a doença apontada e a doença real.

## Tempo de resposta (método)

> O tempo de resposta foi medido no script de avaliação, desde o envio da requisição a cada API até o recebimento da resposta, separadamente para Pl@ntNet e Kindwise, e resumido por mediana, média, mínimo e máximo. Os percentuais são apresentados sempre com as contagens, porque, com poucas imagens, uma única resposta altera vários pontos percentuais.

## 4.3.1 Identificação da espécie

> A espécie de referência apareceu na primeira sugestão em 74 de 90 imagens (82,2%) e entre as quatro primeiras em 85 de 90 (94,4%). O acerto na primeira sugestão foi de 35 de 40 (87,5%) nas imagens de laboratório e de 39 de 50 (78,0%) nas de ambiente real. Considerando apenas as pimentas, a espécie correta foi a primeira sugestão em 67 de 80 imagens (83,8%). Dos 13 erros com pimentas, 3 foram confusões dentro do gênero *Capsicum* (*C. chinense* no lugar de *C. annuum*) e 10 indicaram plantas de outros gêneros, como *Spinacia oleracea* (duas vezes), *Physalis philadelphica*, *Solanum lycopersicum*, *Solanum leucocarpon*, *Glycine max*, *Syringa vulgaris* e *Pentas lanceolata*, com confiança entre 7,9% e 51,0%. Dois desses erros, porém, não são do serviço: as imagens, rotuladas na PlantDoc como pimentão, mostram pimenta-do-reino (*Piper nigrum*), espécie que o Pl@ntNet indicou com 99,5% e 93,3% de confiança. Desconsiderando esses dois erros de rotulagem da base, o acerto na primeira sugestão sobe para 74 de 88 imagens (84,1%). Entre as 10 plantas de outros gêneros, a espécie correta foi a primeira sugestão em 7 casos; nos outros 3 (maçã, framboesa e mirtilo), o serviço indicou outra espécie do mesmo gênero.

## Filtro de espécie (resultado)

> O filtro encaminhou ao diagnóstico 76 das 80 imagens de pimenta (95,0%) e recusou as 10 imagens de outros gêneros (100,0%). Das 4 pimentas recusadas, 2 eram as imagens de pimenta-do-reino rotuladas incorretamente na base, cuja recusa é, na prática, correta, e 2 eram folhas de laboratório identificadas como soja e tomate, sem nenhuma sugestão de *Capsicum* entre as quatro primeiras. A aceitação pelas quatro primeiras sugestões recuperou 6 pimentas que seriam recusadas se apenas a primeira sugestão fosse considerada (o que daria 70 de 80, ou 87,5%), sem aceitar nenhuma planta de outro gênero.

## Diagnóstico de sanidade

> O serviço classificou como doentes 36 das 40 plantas com sintomas (90,0%): 17 de 20 nas imagens de laboratório e 19 de 20 nas de ambiente real. Das 4 restantes, 2 foram recusadas pelo filtro de espécie, 1 ficou fora das categorias e 1, uma folha fotografada em ambiente real, com lesões pequenas e danos de inseto, recebeu sanidade de 99,3% e foi classificada como sadia, o erro mais sensível para o usuário. Entre as 40 plantas sadias, apenas 15 (37,5%) foram classificadas como sadias: 7 de 20 no laboratório e 8 de 20 no ambiente real. Outras 10 ficaram na faixa indefinida, 6 fora das categorias, 2 foram recusadas pelo filtro e 7 foram classificadas como doentes. Nas imagens de laboratório, as 4 sadias classificadas como doentes tiveram *Peronospora* como doença principal; nas de ambiente real, as sugestões foram deficiência nutricional, *Xanthomonas* e excesso de água. No total, o diagnóstico foi correto em 51 das 80 imagens de pimenta (63,8%): 24 de 40 (60,0%) no laboratório e 27 de 40 (67,5%) no ambiente real. O serviço mostrou-se, portanto, muito mais eficaz em reconhecer plantas doentes do que em confirmar a sanidade: errou pouco nas plantas com sintomas, mas hesitou ou indicou doença em mais da metade das plantas sadias. Entre as doenças sugeridas para as 38 plantas com sintomas que receberam diagnóstico, as mais frequentes foram *Xanthomonas* (16), gênero do agente da mancha-bacteriana, e deficiência nutricional (10).

## Tempo de resposta (resultado)

> O tempo mediano da análise completa (Pl@ntNet seguido da Kindwise) foi de 3,21 s, com média de 3,70 s e variação de 2,67 s a 7,19 s em 76 imagens. Isoladamente, o Pl@ntNet respondeu em mediana de 1,47 s (90 imagens) e a Kindwise, em 1,83 s (76 imagens).

## 4.5 Teste de repetição

> Para verificar a estabilidade das respostas, um conjunto preliminar de 17 imagens foi enviado três vezes aos serviços. A espécie na primeira sugestão foi idêntica nas três rodadas em todas as imagens, e a confiança do Pl@ntNet variou em apenas uma delas, em 0,1 ponto percentual. Na Kindwise, a probabilidade de sanidade e a doença principal foram idênticas nas três rodadas para as 15 imagens de pimenta, de modo que nenhuma classificação mudou entre rodadas. O teste não permite distinguir se essa estabilidade decorre de modelos determinísticos ou de armazenamento em cache das respostas para a mesma imagem; além disso, ele avalia o reenvio do mesmo arquivo, e não fotografias diferentes da mesma planta, que constituem a principal fonte de variação no uso real.

---

# Observações

- A classe "Bell_pepper leaf spot" da PlantDoc é mancha foliar em geral, não necessariamente bacteriana; por isso o texto não afirma que todas as plantas com sintomas tinham mancha-bacteriana.
- A PlantDoc é composta de imagens de ambiente real coletadas da internet; várias têm marca d'água de bancos de imagem, e 2 imagens rotuladas como pimentão são pimenta-do-reino.
- Ainda pendente: comparação com a literatura (4.6), que depende dos valores dos artigos citados.

## Referências citadas (conferir no Google Acadêmico antes de usar)

- MOHANTY, S. P.; HUGHES, D. P.; SALATHÉ, M. Using deep learning for image-based plant disease detection. Frontiers in Plant Science, v. 7, 2016.
- SINGH, D. et al. PlantDoc: a dataset for visual plant disease detection. In: CoDS-COMAD, 2020.
