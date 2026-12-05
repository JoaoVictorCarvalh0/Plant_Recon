# Resumo da avaliação do Olho Verde (TCC)

Contexto para quem for ajudar a redigir o capítulo de resultados. Todos os números vêm dos arquivos `resultados_avaliacao.csv` e `referencia.csv`, gerados pelos scripts `experimento.py` e `tabelas.py` do backend. A parte 1 traz os dados; a parte 2, os parágrafos já redigidos com base neles.

---

# Parte 1 — Dados

## O sistema avaliado

- App de identificação de pimenta e diagnóstico de sanidade. O backend (FastAPI) chama duas APIs:
  - **PlantNet**: identificação da espécie (guardadas as 4 primeiras sugestões).
  - **Kindwise (Plant.id v3, health assessment)**: probabilidade de sanidade e doenças sugeridas.
- **Filtro de pimenta**: se o gênero da 1ª sugestão do PlantNet não for *Capsicum*, o app recusa a imagem (HTTP 422) e não chama o Kindwise.
- Termo adotado no texto: **sanidade** = campo `is_healthy.probability` do Kindwise.

## Conjunto de imagens (17)

Estado de referência: 10 sadias, 5 com sintomas, 2 de outros gêneros (usadas só para testar a recusa).

| Arquivo | Origem | Fonte | Espécie de referência | Estado | Quem definiu o rótulo | Condição de captura |
|---|---|---|---|---|---|---|
| pv_sadia_1 a 5 | Bases públicas | PlantVillage, classe `Pepper,_bell___healthy` | *Capsicum annuum* | sadia | rótulo da base | folha isolada, fundo neutro |
| pv_mancha_1 a 5 | Bases públicas | PlantVillage, classe `Pepper,_bell___Bacterial_spot` | *Capsicum annuum* | com sintomas (mancha bacteriana) | rótulo da base | folha isolada, fundo neutro |
| pimenta-de-cheiro.png | Internet | sabordefazenda.com.br (baixada em 14/05/2026) | *Capsicum chinense* | sadia | página de origem + inspeção visual | frutos colhidos em close, fundo desfocado |
| pimenta-rosa.jpg | Internet | infobibos.com.br (baixada em 06/07/2026) | *Schinus terebinthifolia* | não é pimenta | página de origem + inspeção visual | ramo com frutos ao ar livre |
| tomate-organico.jpg | Internet | organicosinbox.com.br (baixada em 21/05/2026) | *Solanum lycopersicum* | não é pimenta | página de origem + inspeção visual | frutos sobre mesa de madeira |
| propria_1 | Fotos próprias | celular, tirada pela tia do autor | *Capsicum chinense* | sadia | tia do autor (cultivo) | frutos colhidos em prato sobre bancada |
| propria_2 | Fotos próprias | celular, tirada pela tia do autor | *Capsicum chinense* | sadia | tia do autor (cultivo) | planta inteira no quintal, luz natural |
| propria_3 | Fotos próprias | celular, tirada pelo avô do autor | *Capsicum frutescens* | sadia | avô do autor, nome popular "pimenta malagueta" | planta em vaso, luz natural |
| propria_4 | Fotos próprias | celular, tirada pelo avô do autor | *Capsicum frutescens* | sadia | avô do autor, nome popular "pimenta malagueta" | planta em vaso, folhas molhadas, luz natural |

- PlantVillage: repositório github.com/spMohanty/PlantVillage-Dataset (pasta `raw/color`), baixado em 03/12/2026; as 5 primeiras imagens de cada classe em ordem alfabética. Nomes originais dos arquivos em `referencia.csv`.
- URLs completas das imagens da internet em `referencia.csv`.
- Nenhuma identificação das fotos próprias foi confirmada botanicamente. Os rótulos das fotos próprias foram registrados após a execução do teste.
- Sinônimos aceitos na comparação de espécie: *Lycopersicon esculentum* = *Solanum lycopersicum*; *Schinus terebinthifolius* = *S. terebinthifolia*. O autor do nome ("L.", "Jacq.") é ignorado.

## Regras de acerto (diagnóstico)

- **Sadia**: sanidade > 75%.
- **Indefinida**: sanidade > 50% e ≤ 75%.
- **Doente**: sanidade ≤ 50% e alguma doença > 20%.
- **Fora das categorias**: sanidade ≤ 50% sem doença > 20%.
- Acerto = referência sadia classificada "Sadia", ou referência com sintomas classificada "Doente". A regra mede **detecção de anomalia**, não se a doença apontada é a real.

## Identificação da espécie e diagnóstico por origem

| Origem | Imagens | Espécie na 1ª sugestão | Espécie entre as 4 primeiras | Diagnóstico correto |
|---|---|---|---|---|
| Fotos próprias | 4 | 4/4 (100%) | 4/4 (100%) | 1/4 (25%) |
| Bases públicas | 10 | 9/10 (90%) | 10/10 (100%) | 7/10 (70%) |
| Internet | 3 | 3/3 (100%) | 3/3 (100%) | 1/1 (100%) |
| Total | 17 | 16/17 (94%) | 17/17 (100%) | 9/15 (60%) |

- Só pimentas: 14/15 (93%) na 1ª sugestão, 15/15 entre as 4 primeiras.
- Único erro de espécie: `pv_sadia_4` (*C. annuum*), 1ª sugestão *C. chinense* (confiança 30,8%), *C. annuum* em 2º. Confusão dentro do gênero; a imagem foi aceita e diagnosticada normalmente.
- O diagnóstico da Internet tem denominador 1 porque pimenta-rosa e tomate foram recusados (corretamente) antes do Kindwise.

## Matriz de confusão (diagnóstico de sanidade)

| Estado de referência | Sadia | Indefinida | Doente | Fora das categorias | Total |
|---|---|---|---|---|---|
| Sadia | 4 | 4 | 0 | 2 | 10 |
| Com sintomas | 0 | 0 | 5 | 0 | 5 |

- Nenhuma sadia classificada como doente; nenhuma doente classificada como sadia. Os erros foram sempre pelo lado da cautela.
- Sadias corretas por origem: 2/5 bases públicas, 1/1 internet, 1/4 fotos próprias.
- As 2 "fora das categorias" são fotos próprias sadias (sanidade 29,1% e 47,9%; maior doença 15,0% e 15,8%). Segundo o autor, eram manchas superficiais, não doença (por inspeção visual), que devem ter reduzido a sanidade.
- Doença principal nas 5 com sintomas (mancha bacteriana): *Xanthomonas* em 3/5 (agente da mancha bacteriana), *Hyaloperonospora* em 1, "nutrient deficiency" em 1.
- Fotos próprias acertam menos no diagnóstico (25%) que a base pública (70%). As da base são folhas isoladas em fundo neutro; as próprias mostram planta inteira ou frutos, com fundo e luz natural (relaciona-se com Fenu e Malloci, 2022).

### Respostas por imagem (rodada 1)

| Imagem | 1ª espécie | Confiança | Sanidade | Doença principal (prob.) | Classe |
|---|---|---|---|---|---|
| pv_sadia_1 | C. annuum | 75,4 | 55,4 | Peronospora (11,6) | Indefinida |
| pv_sadia_2 | C. annuum | 81,9 | 70,3 | Peronospora (10,8) | Indefinida |
| pv_sadia_3 | C. annuum | 80,7 | 77,0 | feeding damage by insects (11,6) | Sadia |
| pv_sadia_4 | C. chinense | 30,8 | 94,8 | feeding damage by insects (3,4) | Sadia |
| pv_sadia_5 | C. annuum | 77,9 | 71,1 | Peronospora (7,2) | Indefinida |
| pv_mancha_1 | C. annuum | 55,8 | 0,5 | Xanthomonas (56,9) | Doente |
| pv_mancha_2 | C. annuum | 53,5 | 0,8 | Xanthomonas (42,4) | Doente |
| pv_mancha_3 | C. annuum | 73,6 | 0,0 | Xanthomonas (78,8) | Doente |
| pv_mancha_4 | C. annuum | 57,7 | 1,0 | Hyaloperonospora (30,6) | Doente |
| pv_mancha_5 | C. annuum | 29,9 | 4,1 | nutrient deficiency (33,1) | Doente |
| pimenta-de-cheiro | C. chinense | 63,9 | 98,7 | feeding damage by insects (0,4) | Sadia |
| pimenta-rosa | Schinus terebinthifolius | 61,1 | — | recusada (não é pimenta) | — |
| tomate-organico | Lycopersicon esculentum | 22,7 | — | recusada (não é pimenta) | — |
| propria_1 | C. chinense | 50,1 | 29,1 | nutrient deficiency (15,0) | Fora das categorias |
| propria_2 | C. chinense | 33,2 | 99,1 | feeding damage by insects (2,7) | Sadia |
| propria_3 | C. frutescens | 52,4 | 54,3 | Hemiptera (13,2) | Indefinida |
| propria_4 | C. frutescens | 45,2 | 47,9 | leaf miners (15,8) | Fora das categorias |

## Tempo de resposta (segundos)

Medido no script de avaliação, do envio da requisição a cada API até a resposta, a partir de um PC (não inclui o envio do celular nem a exibição no app). Rodada 1.

| Etapa | n | Mediana | Média | Mínimo | Máximo |
|---|---|---|---|---|---|
| PlantNet | 17 | 1,40 | 1,64 | 1,11 | 2,95 |
| Kindwise | 15 | 1,80 | 2,07 | 1,66 | 3,17 |
| Análise completa (PlantNet + Kindwise) | 15 | 3,20 | 3,71 | 2,77 | 6,12 |

O máximo de 6,12 s é a `pimenta-de-cheiro.png` (1,1 MB); as demais imagens têm menos de 300 KB.

## Teste de repetição

Cada uma das 17 imagens foi enviada 3 vezes (51 envios ao PlantNet; 45 ao Kindwise, só para as 15 pimentas).

| Item comparado | Idêntico nas 3 rodadas |
|---|---|
| Espécie na 1ª sugestão | 17/17 |
| Confiança do PlantNet | 16/17 (única variação: `pv_mancha_4`, 57,7% → 57,6%) |
| Sanidade do Kindwise | 15/15 (variação 0,0 p.p.) |
| Doença principal | 15/15 |
| Classificação (Sadia/Indefinida/Doente/Fora) | 15/15 |

- A matriz de confusão e a tabela por origem não mudam com a rodada escolhida.
- Não é possível distinguir se a estabilidade vem de modelo determinístico ou de cache do servidor para a mesma imagem.
- A variação relevante no uso real vem de fotos diferentes da mesma planta, não do reenvio do mesmo arquivo.

## Limitações a declarar

- Seleção por conveniência; amostra pequena (cada foto própria vale 25 p.p.).
- Rótulos das fotos próprias registrados após a execução do teste; identificação por familiares, pelo nome popular, sem confirmação botânica. Os frutos das fotos 3 e 4 (arredondados, roxos/creme) lembram pimenta ornamental mais do que a malagueta típica.
- Limiares (75%, 50%, 20%) definidos pelo autor, não calibrados com dados.
- O app exibe "saudável" a partir de 50% de sanidade; o critério de avaliação usa 75%.
- Tempos medidos de um PC, em uma única execução.
- Ainda não feito: teste da mesma planta em condições diferentes (luz, distância); comparação com a literatura (4.6), que depende dos valores reportados nos artigos citados.

## Referências citadas

- HUGHES, D. P.; SALATHÉ, M. An open access repository of images on plant health to enable the development of mobile disease diagnostics. arXiv:1511.08060, 2015.
- MOHANTY, S. P.; HUGHES, D. P.; SALATHÉ, M. Using deep learning for image-based plant disease detection. Frontiers in Plant Science, v. 7, 2016.
- Conferir os dados no Google Acadêmico antes de usar.

---

# Parte 2 — Parágrafos já redigidos

## Definição de sanidade

> Denominou-se probabilidade de sanidade o valor retornado pela API Kindwise no campo `is_healthy.probability`, que expressa a probabilidade estimada pelo modelo de a planta não apresentar doença.

## Conjunto e rótulos (método)

> O conjunto reuniu 17 imagens, das quais 10 de plantas sadias, 5 de plantas com sintomas visíveis e 2 de plantas de outros gêneros (pimenta-rosa e tomate), usadas para verificar a recusa de espécies que não são pimenta. A Tabela [N] mostra os acertos por origem.

> O rótulo de referência de cada imagem (espécie e estado sanitário) foi definido de forma independente da resposta das APIs. Para as imagens da base PlantVillage, adotou-se o rótulo da própria base; para as imagens da internet, a espécie indicada na página de origem, confirmada por inspeção visual; e, para as fotos próprias, a espécie e o estado sanitário informados por familiares do autor responsáveis pelo cultivo, pelo nome popular, sem confirmação botânica. Nas fotos próprias, o rótulo foi registrado após a execução do teste, o que constitui uma limitação do procedimento. Cada imagem foi registrada em planilha (arquivo `referencia.csv`) com identificador, origem, fonte, rótulo de referência e condição de captura. Como a seleção foi por conveniência, o conjunto não representa uma população maior de imagens (Stratton, 2023): ele descreve o comportamento do protótipo nessas imagens, e não a exatidão geral dos serviços.

## Regras de acerto (método)

> No diagnóstico, as regras de acerto dependeram do estado de referência da planta. Para plantas sadias, contou-se acerto quando a probabilidade de sanidade devolvida foi superior a 75%. Para plantas com sintomas visíveis, contou-se acerto quando a probabilidade de sanidade foi de no máximo 50% e a probabilidade de ao menos uma doença foi superior a 20%. Respostas com probabilidade de sanidade acima de 50% e até 75% foram contadas como indefinidas, por indicarem baixa confiança do modelo, e respostas com sanidade de no máximo 50% sem doença acima de 20% foram contadas como fora das categorias. Ressalta-se que o critério avalia a detecção de anomalia, e não a correspondência entre a doença apontada e a doença real.

## Tempo de resposta (método)

> O tempo de resposta foi medido no script de avaliação, desde o envio da requisição a cada API até o recebimento da resposta, separadamente para PlantNet e Kindwise, e resumido por mediana, média, mínimo e máximo. Os percentuais são apresentados sempre com as contagens, porque, com poucas imagens, uma única resposta altera vários pontos percentuais.

## 4.3.1 Identificação da espécie

> A espécie de referência apareceu na primeira sugestão em 16 de 17 imagens (94%) e entre as quatro primeiras em 17 de 17 (100%). Por origem, o acerto na primeira sugestão foi de 4 de 4 nas fotos próprias, 9 de 10 nas bases públicas e 3 de 3 nas imagens da internet. O único erro ocorreu em uma imagem de *Capsicum annuum* da base PlantVillage, para a qual a primeira sugestão foi *Capsicum chinense*, com confiança de 30,8%, e a espécie correta apareceu na segunda posição. Trata-se, portanto, de uma confusão dentro do gênero *Capsicum*, e não com plantas de outros gêneros. Esse erro não comprometeu o funcionamento do aplicativo, já que o filtro de aceitação considera o gênero e a imagem foi encaminhada normalmente ao diagnóstico.

(Versão alternativa, só com pimentas: 14 de 15 (93%) na primeira sugestão e 15 de 15 entre as quatro primeiras; acrescentar que pimenta-rosa e tomate foram identificados corretamente e recusados por não pertencerem ao gênero *Capsicum*.)

## Diagnóstico de sanidade

> O serviço reconheceu como doentes as 5 plantas com sintomas (100%) e classificou como sadias 4 das 10 plantas sadias (40,0%). Outras 4 plantas sadias ficaram na faixa indefinida, e as 2 restantes, ambas fotos próprias, receberam sanidade inferior a 50% sem que nenhuma doença superasse 20% de probabilidade, ficando fora das categorias definidas. Nenhuma resposta classificou uma planta sadia como doente ou uma doente como sadia. O serviço errou, portanto, sempre pelo lado da cautela: não deixou passar nenhuma planta doente, que é o erro mais sensível para o usuário porque pode atrasar o manejo, mas hesitou em confirmar a sanidade de 6 das 10 plantas sadias. Entre as doenças sugeridas para as plantas com sintomas, a mais frequente foi *Xanthomonas*, indicada como principal em 3 das 5 imagens, gênero que corresponde ao agente causal da mancha bacteriana presente nessas folhas. Nas outras 2 imagens, as sugestões principais foram *Hyaloperonospora* e deficiência nutricional.

> Nas duas fotos próprias fora das categorias, as plantas estavam sadias, mas apresentavam manchas superficiais em frutos e folhas que, por inspeção visual, não correspondiam a doença; essas manchas provavelmente reduziram a probabilidade de sanidade estimada pelo modelo.

## 4.5 Teste de repetição (rascunho)

> Para verificar a estabilidade das respostas, cada uma das 17 imagens foi enviada três vezes aos serviços. A espécie na primeira sugestão foi idêntica nas três rodadas em todas as imagens, e a confiança do PlantNet variou em apenas uma delas, em 0,1 ponto percentual. No Kindwise, a probabilidade de sanidade e a doença principal foram idênticas nas três rodadas para as 15 imagens de pimenta, de modo que nenhuma classificação mudou entre rodadas. Os resultados apresentados não dependem, portanto, do envio escolhido. O teste não permite distinguir se essa estabilidade decorre de modelos determinísticos ou de armazenamento em cache das respostas para a mesma imagem; além disso, ele avalia o reenvio do mesmo arquivo, e não fotografias diferentes da mesma planta, que constituem a principal fonte de variação no uso real.
