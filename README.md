# Transaction Anomaly Detector — anomalias transacionais explicáveis

Detector **explicável** de anomalias transacionais sobre dados **100%
sintéticos**: 12 regras versionadas (velocidade, valor fora do perfil,
horário/local/dispositivo atípicos, beneficiário novo, fracionamento
aparente, entrada e saída rápidas, teste de cartão, dispositivo
compartilhado, conta nova e conta dormente) produzem um score 0–100, a
explicação regra a regra — evidência, peso, fonte pública do sinal e
explicações legítimas possíveis — e uma recomendação de revisão humana.
Acompanha um gerador de transações sintéticas rotuladas e a avaliação
(precisão/revocação) sobre elas. Somente biblioteca padrão do Python.

> **English summary:** An explainable transaction-anomaly detector over
> fully synthetic data. Twelve versioned rules (velocity, amount vs.
> account profile, unusual hour/country/device, new beneficiary,
> apparent structuring, rapid in-and-out, card testing, shared device,
> new account, dormant reactivation) produce a 0–100 triage score with a
> rule-by-rule explanation — evidence, weight, public source of each
> signal, and possible legitimate explanations — plus a human-review
> recommendation. Includes a labeled synthetic transaction generator and
> precision/recall evaluation. Defensive and educational: heuristic
> weights, no production detection promise, human review always.

## O contexto: a fraude mora depois da abertura da conta

A Sumsub é uma empresa que verifica identidade para outras empresas —
quando um aplicativo pede foto do documento e selfie para abrir conta, é
uma empresa como ela que confere. Como faz milhões de verificações, ela
publica relatórios anuais sobre como os fraudadores atacam. Para este
projeto, quatro achados públicos importam:

- **76% das tentativas de fraude acontecem depois do KYC**, durante o uso
  normal da conta — não no cadastro (Identity Fraud Report 2024).
  Verificar na entrada não basta: é preciso **monitoramento transacional
  contínuo**, que é exatamente a camada que este detector exercita.
- **O depósito é a etapa mais atacada** no iGaming (41,9% dos operadores),
  e **abuso de bônus** foi citado por 63,8% deles (iGaming Report 2025).
  Daí as regras de entrada-e-saída rápidas e de conta nova movimentando
  valor alto.
- **Mulas de dinheiro são 11% da fraude de primeira parte** (quando quem
  se verifica é o próprio fraudador), enquanto **tomada de conta (ATO,
  19%)** e **teste de cartão (17%)** lideram a fraude de terceira parte,
  feita por atacante externo (Identity Fraud Report 2025–2026). Os cinco
  padrões injetados pelo gerador vêm dessas tipologias.
- **Fraudadores preferem atacar entre 4h e 8h da manhã**, quando as
  equipes de compliance estão offline (iGaming Report 2025) — a regra de
  horário atípico combina esse contexto com o perfil da própria conta.

Os sinais (*red flags*) seguem os guias públicos de monitoramento
transacional e AML da Sumsub, que por sua vez citam a orientação do
FATF/GAFI: alta frequência em curto período, depósito e saque rápidos em
conta recém-criada, mesmo IP/dispositivo operando várias contas, valores
logo abaixo de limites e risco geográfico. Fatos e números são citados
com atribuição e link; nenhum texto, gráfico ou imagem dos relatórios é
copiado. Os dados são da base de verificações da própria Sumsub — não
são estatísticas nacionais nem do mercado inteiro. Detalhe regra a regra
em [`docs/fontes-e-red-flags.md`](docs/fontes-e-red-flags.md).

## Como funciona

1. **Gerador sintético rotulado** (`generator.py`): contas fictícias com
   perfil próprio (mediana de gasto, beneficiários habituais, horário
   típico, país, dispositivo) geram histórico legítimo; depois são
   injetados cinco padrões documentados — `money_mule` (conta mula),
   `card_testing` (teste de cartão), `account_takeover` (tomada de
   conta), `structuring` (fracionamento) e `velocity_shared_device`
   (rajada em dispositivo compartilhado). Reproduzível por seed.
2. **Detector** (`detector.py` + `rules.json` versionado): processa o
   fluxo em ordem cronológica mantendo o perfil de cada conta e índices
   de dispositivo/IP. Cada regra disparada soma seu peso (teto 100) e
   registra a evidência concreta ("valor 9.520,51 é 72,6x a mediana
   histórica da conta"), a fonte pública e explicações legítimas.
3. **Fila de alertas**: score ≥ 20 entra na fila; faixas baixo (20–29),
   médio (30–69) e alto (70–100) com recomendação de revisão humana —
   nunca bloqueio automático só pelo score.
4. **Avaliação** (`evaluate.py`): precisão, revocação e F1 no limiar de
   positivo (score ≥ 30), revocação por padrão e por episódio, e
   varredura de limiares.

## Resultado no conjunto sintético padrão

`evaluate --seed 42 --accounts 40` (1.281 transações: 1.200 legítimas,
81 anômalas injetadas em 20 episódios), limiar score ≥ 30:

| Métrica | Valor |
|---|---|
| Precisão | 0,959 (47 acertos, 2 falsos positivos) |
| Revocação por transação | 0,580 |
| Revocação por episódio | 1,000 (20/20 episódios geraram alerta) |
| F1 | 0,723 |

A revocação por transação é menor de propósito e por construção: num
padrão em rajada (teste de cartão, fracionamento, velocidade), as
primeiras transações ainda são indistinguíveis de uso legítimo — o sinal
só existe quando a sequência se forma. Por isso a avaliação reporta
também a revocação **por episódio**. Padrões de evento único (tomada de
conta e conta mula) têm revocação 1,000 por transação nesse conjunto.
Estes números medem a coerência entre gerador e regras; **não** são
desempenho em produção.

## Uso

Requer Python ≥ 3.10, sem dependências externas.

```bash
export PYTHONPATH=src

# Demonstração completa: gera, avalia e mostra os principais alertas
python -m transaction_anomaly_detector demo

# Gerar transações sintéticas rotuladas (CSV ou JSON pela extensão)
python -m transaction_anomaly_detector generate --seed 42 --accounts 40 \
    --output transactions.csv

# Pontuar um arquivo e emitir a fila de alertas (Markdown ou JSON)
python -m transaction_anomaly_detector detect --input transactions.csv
python -m transaction_anomaly_detector detect --input transactions.csv \
    --format json --threshold 30 --output alertas.json

# Precisão/revocação sobre dados rotulados (ou gerando na hora)
python -m transaction_anomaly_detector evaluate --input transactions.csv
python -m transaction_anomaly_detector evaluate --seed 7 --accounts 60

# Listar as regras versionadas e suas fontes
python -m transaction_anomaly_detector rules
```

Como biblioteca:

```python
from transaction_anomaly_detector import Detector, generate, evaluate

txs = generate(seed=42, accounts=40)
for alert in Detector().alerts(txs)[:5]:
    print(alert.tx_id, alert.score, alert.band,
          [r.rule_id for r in alert.rules])
print(evaluate(txs)["precision"], evaluate(txs)["episode_recall"])
```

Formato de entrada (CSV/JSON): `tx_id, account_id, timestamp` (ISO 8601),
`amount, tx_type` (`transfer|deposit|withdrawal|card_payment`),
`beneficiary_id, channel, country, device_id, ip_id, account_age_days,
label` (opcional; só para avaliação). Exemplo em
[`examples/transactions-sample.csv`](examples/transactions-sample.csv) e
fila correspondente em
[`examples/alerts-sample.md`](examples/alerts-sample.md).

Testes (23, somente `unittest`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Regras (v1.0.0, em `src/transaction_anomaly_detector/rules.json`)

| Regra | Peso | Sinal |
|---|---|---|
| `velocity_count` | 30 | ≥5 transações em 60 min |
| `amount_outlier` | 25 | valor >5x a mediana histórica da conta |
| `unusual_hour` | 15 | madrugada (0h–5h) nunca usada pela conta |
| `unusual_location` | 20 | país nunca visto no histórico |
| `new_beneficiary_large` | 20 | beneficiário novo com valor >3x a mediana |
| `structuring` | 35 | ≥3 valores logo abaixo de 10.000 em 24h |
| `rapid_in_out` | 30 | saída ≥80% do depósito em até 2h |
| `card_testing` | 40 | ≥4 microtransações de cartão em 30 min |
| `new_device` | 15 | dispositivo nunca visto na conta |
| `shared_device` | 25 | mesmo dispositivo/IP em ≥3 contas |
| `new_account_high_value` | 20 | conta com ≤7 dias movimentando ≥5.000 |
| `dormant_reactivation` | 20 | ≥90 dias parada e valor >3x a mediana |

Pesos e limiares são heurísticos e editáveis no JSON versionado; cada
regra carrega a fonte pública do sinal e explicações legítimas possíveis.

## Glossário

- **KYC** (*Know Your Customer*): verificação de identidade na abertura
  da conta. **Pós-KYC**: tudo o que acontece depois, no uso da conta.
- **Monitoramento transacional**: acompanhamento contínuo das transações
  em busca de padrões anômalos, camada complementar ao KYC.
- **Red flag**: sinal de alerta documentado (ex.: depósito e saque
  rápidos) que justifica olhar mais de perto — não é prova de fraude.
- **Conta mula** (*money mule*): conta usada para receber e repassar
  dinheiro de origem ilícita, muitas vezes pelo próprio titular recrutado.
- **ATO** (*account takeover*): tomada de conta — atacante externo assume
  a conta de uma pessoa real.
- **Teste de cartão** (*card testing*): microtransações repetidas para
  validar cartões roubados antes de usá-los em compras maiores.
- **Fracionamento** (*structuring*): dividir valores para ficar logo
  abaixo de limites de reporte/controle.
- **Precisão**: dos alertas emitidos, quantos eram anomalia de verdade.
  **Revocação** (*recall*): das anomalias existentes, quantas foram
  sinalizadas. **Episódio**: uma sequência injetada de um mesmo padrão
  numa conta.
- **Score de triagem**: soma de pesos para ordenar a fila de revisão;
  não é probabilidade de fraude.

## Limites

- **Só dados sintéticos.** Nenhuma conexão com banco, exchange ou dado
  real; nenhum dado pessoal. O gerador inventa perfis e padrões a partir
  de tipologias públicas — não imita pessoas nem instituições reais.
- **Sem promessa de detecção.** Pesos heurísticos, limiares arbitrários e
  avaliação sobre o próprio gerador. Uso real exigiria calibração com
  dados próprios, validação temporal, análise de falso positivo por
  segmento e revisão humana — nada aqui é produto nem serviço.
- **Ângulo defensivo.** O projeto descreve padrões em nível de sinais e
  controles para triagem; não ensina a cometer fraude, testar cartão,
  operar conta mula ou burlar monitoramento.
- **Falso positivo é esperado**: viagem, troca de celular, compra grande
  planejada e transferência entre contas próprias disparam regras — por
  isso cada alerta lista explicações legítimas e pede revisão humana.
- Regras de perfil precisam de histórico mínimo; conta sem passado só é
  coberta pelas regras absolutas (conta nova, velocidade, fracionamento).

## Estrutura

```
src/transaction_anomaly_detector/
  models.py      Transaction, Alert, TriggeredRule
  rules.json     regras versionadas (peso, limiares, fonte, explicações)
  detector.py    motor de regras explicável
  generator.py   transações sintéticas rotuladas (5 padrões)
  evaluate.py    precisão/revocação/F1, por padrão e por episódio
  io.py          CSV/JSON
  report.py      fila de alertas e avaliação em Markdown
  cli.py         generate | detect | evaluate | demo | rules
tests/           23 testes unittest
docs/            fontes e red flags, regra a regra
examples/        amostra sintética e fila de alertas correspondente
```

## Fontes públicas

- Sumsub, *Identity Fraud Report 2024* — https://sumsub.com/fraud-report-2024/
- Sumsub, *Identity Fraud Report 2025–2026* — https://sumsub.com/fraud-report-2025/
- Sumsub, *State of Identity Verification in the iGaming Industry 2025* —
  https://sumsub.com/igaming-report-2025/
- Sumsub, *Crypto Transaction Monitoring Guide* (red flags a partir de
  orientação do FATF/GAFI) —
  https://sumsub.com/blog/how-to-handle-transaction-monitoring/
- Sumsub, *Crypto Fraud and AML/CTF Compliance Guide* —
  https://sumsub.com/blog/crypto-aml-guide/

Fatos e números citados com atribuição; os dados-fonte pertencem à
Sumsub e foram obtidos de páginas públicas. Nenhum texto dos relatórios
foi copiado.

## Licença

MIT — ver [`LICENSE`](LICENSE).
