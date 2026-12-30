# Segmentação RFM de clientes — Olist ツ

Projeto de **estudo** em análise de dados (em formação, sem senioridade):
segmentar os clientes do marketplace Olist por **Recência, Frequência e
Monetário (RFM)** para responder uma pergunta de negócio simples:

> **Quem vale reativar primeiro — e quem acabou de chegar e não pode esfriar?**

![Clientes e % da receita por segmento RFM](results/segmentos.svg)

## Resultado em uma frase

Só **3,00% dos clientes compraram mais de uma vez** (2.801 de 93.357).
A maior fatia da receita histórica está em quem já esfriou: o segmento
**Em risco valiosos** reúne 14.535 clientes (15,57% da base) e
**29,24% da receita** (R$ 4.509.685,83), com recência média de 393 dias.
É ali que uma campanha de reativação tem mais retorno potencial — antes
de gastar para adquirir cliente novo.

## Números conferidos

Data de referência: **30/08/2018** (um dia após a última compra do recorte).

| Indicador | Valor |
|---|---:|
| Pedidos entregues com pagamento | 96.477 |
| Clientes únicos (`customer_unique_id`) | 93.357 |
| Receita (soma de `payment_value`) | R$ 15.422.461,77 |
| Clientes com recompra (frequência ≥ 2) | 2.801 (3,00%) |

Os mesmos totais são calculados em **SQL** (`sql/01_rfm.sql`, SQLite) e em
**Pandas** (`src/rfm.py`); o script compara os dois e falha se divergirem
(clientes, frequência total e receita). Teste em `tests/test_rfm.py`.

## Segmentos

| Segmento | Clientes | % clientes | Receita (R$) | % receita | Ticket/cliente (R$) | Recência média (dias) |
|---|---:|---:|---:|---:|---:|---:|
| Em risco valiosos | 14.535 | 15,57% | 4.509.685,83 | 29,24% | 310,26 | 393,0 |
| Regulares | 28.918 | 30,98% | 3.531.907,21 | 22,90% | 122,14 | 188,1 |
| Novos | 18.051 | 19,34% | 2.949.536,39 | 19,12% | 163,40 | 45,4 |
| Potenciais valiosos | 7.240 | 7,76% | 2.195.121,08 | 14,23% | 303,19 | 135,8 |
| Hibernando | 22.808 | 24,43% | 1.664.700,69 | 10,79% | 72,99 | 395,5 |
| Campeões | 989 | 1,06% | 367.748,97 | 2,38% | 371,84 | 88,7 |
| Fiéis | 816 | 0,87% | 203.761,60 | 1,32% | 249,71 | 183,1 |

Resumo em [`results/resumo_segmentos.csv`](results/resumo_segmentos.csv);
gráfico também em `results/segmentos.png` (gerado pelo script; a versão
SVG acima é a que o GitHub renderiza neste README).

## Método

1. **Recorte**: pedidos com `order_status = 'delivered'` e com pagamento
   registrado. Um pedido entregue sem pagamento ficou fora (ver Limites).
2. **Cliente certo**: o agrupamento é por `customer_unique_id`, não por
   `customer_id` — na base Olist, `customer_id` muda a cada pedido, então
   agrupar por ele fingiria que ninguém recompra.
3. **RFM por cliente**: recência = dias entre a última compra e a data de
   referência; frequência = pedidos distintos; monetário = soma dos
   pagamentos (pagamentos parcelados/divisões somados por pedido antes).
4. **Scores 1–5**: recência e monetário por quintis; frequência em faixas
   explícitas (1, 2, 3, 4, 5+), porque 97% da base comprou uma vez só e
   quintil de frequência não separaria nada.
5. **Regras de segmento** (nesta ordem, em `src/rfm.py`):
   - **Campeões**: frequência ≥ 2, recência alta (score ≥ 4) e monetário alto (≥ 4);
   - **Fiéis**: frequência ≥ 2 e score de recência ≥ 3;
   - **Novos**: score de recência 5 e frequência 1;
   - **Potenciais valiosos**: recência ≥ 4 e monetário ≥ 4;
   - **Em risco valiosos**: recência ≤ 2 e monetário ≥ 4;
   - **Hibernando**: recência ≤ 2;
   - **Regulares**: o restante.

## Recomendação

1. **Reativar Em risco valiosos primeiro** (14.535 clientes, 29,24% da
   receita, ticket médio R$ 310,26): já provaram que gastam bem; o
   problema é tempo sem comprar (393 dias em média), não valor.
2. **Não deixar os Novos esfriarem** (18.051 clientes, recência média de
   45 dias, 19,12% da receita): segunda compra é o gargalo da base
   inteira (só 3,00% recompram), então pós-venda e oferta de segunda
   compra valem mais aqui do que desconto genérico.
3. **Cuidar dos Campeões sem gastar muito** (989 clientes, maior ticket:
   R$ 371,84): são poucos e já compram; reconhecimento e acesso
   antecipado custam pouco perto do valor deles.

## Limites honestos

- **Frequência baixíssima**: com 97% de compra única, o "F" do RFM quase
  não discrimina; os segmentos dependem mais de recência e monetário.
  Num e-commerce com recompra normal, as regras teriam de ser refeitas.
- **Dataset antigo (2016–2018)**: é o recorte público da Olist; serve para
  estudar método, não para decidir campanha real hoje.
- **1 pedido entregue sem pagamento foi excluído** do recorte (sem
  `payment_value`, ele não entra no monetário). É por isso que o total é
  96.477 pedidos, não 96.478.
- **Receita = valor pago** (`payment_value`, inclui frete e parcelamento
  como registrado), não lucro nem margem.
- Segmento é fotografia na data de referência, não previsão: ninguém foi
  acompanhado depois de 30/08/2018 para validar se "em risco" realmente
  não voltou.
- A base por cliente (`rfm_clientes.csv`, com ids anonimizados) **não é
  publicada**: só o resumo por segmento vai para o repositório.

## Como rodar

Requer os CSVs públicos da Olist (Kaggle: *Brazilian E-Commerce Public
Dataset by Olist*) em `/tmp/olist/` — caminho definido em `src/rfm.py`
(`DATA`), ajuste se os seus estiverem em outro lugar.

```bash
pip install pandas matplotlib
python3 src/rfm.py        # gera results/ e confere SQL × Pandas
python3 -m pytest tests   # ou rode test_totals() direto
```

## Estrutura

```
sql/01_rfm.sql              RFM em SQL (SQLite)
src/rfm.py                  carga, scores, segmentos, resumo e gráfico
tests/test_rfm.py           totais SQL/Pandas e sanidade dos segmentos
results/resumo_segmentos.csv
results/segmentos.svg       gráfico do README
results/segmentos.png       gráfico gerado pelo script (local)
```

## Parâmetros de segurança e código limpo

Regra permanente dos meus projetos (definida em 30/12/2026): revisar antes
de publicar — nenhum segredo no frontend, entradas validadas, consultas
parametrizadas, saída escapada contra XSS, permissão conferida em acesso
por id (IDOR/BOLA), servidor sem chamar endereço arbitrário (SSRF), senha
só com hash forte e salt, limite contra abuso de requisições, rotas
administrativas sem exposição/enumeração e erro genérico para o usuário.
Código limpo: nomes claros, funções pequenas com uma responsabilidade,
erro explícito, testes das regras e refatoração sem mudar comportamento.
Abaixo, o que se aplica **neste** projeto — sem afirmar proteção que ele
não tem.

- **Aplica:** nenhum segredo no repositório (não há credencial nem chave;
  os dados brutos ficam fora, em `/tmp/olist`); privacidade por desenho —
  só o resumo agregado por segmento é publicado, a tabela por cliente com
  ids (mesmo anonimizados) fica fora do Git via `.gitignore`; números
  conferidos em duas ferramentas (SQL × Pandas) com `assert` explícito se
  divergirem; teste automatizado dos totais.
- **Não se aplica:** não há servidor, login, senha, formulário, upload,
  pagamento nem rota administrativa — então XSS, CSRF, IDOR/BOLA, SSRF,
  rate limit e hash de senha não têm onde atuar aqui. A consulta SQL é
  fixa, sem entrada de usuário (nada para parametrizar); se um dia ela
  receber filtro externo, entra parametrizada.
- **Código limpo:** um script com funções separadas (carga, RFM,
  segmento), regra de segmento legível em um lugar só e limites escritos
  neste README em vez de escondidos.

<sub>oguro</sub>
