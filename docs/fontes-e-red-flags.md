# Fontes e red flags, regra a regra

Este documento registra de onde vem cada sinal do detector. Regra de uso:
só fatos e números de páginas públicas oficiais, com atribuição e link;
nenhum texto, gráfico ou imagem copiado; nenhum relatório atrás de
cadastro baixado. Os dados dos relatórios são da base de verificações da
própria Sumsub — não são estatísticas nacionais nem do mercado inteiro.

## Contexto que justifica a camada transacional

- **76% das tentativas de fraude acontecem depois do KYC**, durante a
  atividade do usuário (Sumsub, *Identity Fraud Report 2024*,
  https://sumsub.com/fraud-report-2024/). É o argumento central para
  monitoramento contínuo em vez de só verificação na abertura.
- **Depósito é a etapa mais atacada no iGaming** (41,9% dos operadores),
  seguido de registro (23,8%) e saques (22,9%); **abuso de bônus** foi
  citado por 63,8% dos operadores (Sumsub, *iGaming Report 2025*,
  https://sumsub.com/igaming-report-2025/).
- **Fraude de primeira parte** (quem se verifica é o fraudador):
  identidade sintética 21%, abuso de chargeback 16%, fraude de aplicação
  14%, deepfakes 11%, **mulas de dinheiro 11%**. **Fraude de terceira
  parte** (atacante externo): roubo de identidade 28%, **tomada de conta
  19%**, **teste de cartão 17%**, engenharia social 16%, bots 12%
  (Sumsub, *Identity Fraud Report 2025–2026*,
  https://sumsub.com/fraud-report-2025/).
- **Horário de ataque**: fraudadores preferem 4h–8h da manhã; usuários
  legítimos concentram-se no fim do dia (Sumsub, *iGaming Report 2025*).

## Red flags dos guias públicos

O *Crypto Transaction Monitoring Guide* da Sumsub
(https://sumsub.com/blog/how-to-handle-transaction-monitoring/) organiza
red flags a partir de orientação do FATF/GAFI em três famílias, todas
refletidas nas regras:

1. **Anonimato/coordenação** — moedas privadas, exchanges não licenciadas,
   proxies e **mesmo IP operando várias carteiras/contas**
   → regra `shared_device`.
2. **Comportamento transacional** — **alta frequência em curto período**
   (→ `velocity_count`), **depósito e saque rápidos em conta
   recém-criada** (→ `rapid_in_out`, `new_account_high_value`).
3. **Risco geográfico** — transações ligadas a jurisdições de maior risco
   ou mudança abrupta de localização (→ `unusual_location`, aqui na forma
   conservadora "país nunca visto no perfil da conta", sem lista de
   países de risco).

O guia AML da Sumsub (https://sumsub.com/blog/crypto-aml-guide/) cobre
tipologias de lavagem e monitoramento contínuo; dele vem o sinal de
**fracionamento logo abaixo de limites** (→ `structuring`), red flag
clássica de lavagem de dinheiro na orientação do FATF/GAFI.

## Sinais de perfil (desvio do comportamento esperado)

Quatro regras não vêm de um número específico de relatório, e sim do
princípio de monitoramento por perfil que os guias pressupõem — comparar
a transação com o comportamento histórico do próprio cliente:

- `amount_outlier` — valor muito acima da mediana histórica da conta;
- `new_beneficiary_large` — beneficiário nunca pago recebendo valor
  relevante (padrão típico de ATO e de engenharia social, tipologias
  acima);
- `unusual_hour` — madrugada nunca usada pela conta (contexto do horário
  de ataque do iGaming Report);
- `new_device` — dispositivo nunca visto (mudança abrupta de
  dispositivo/telemetria aparece nos ataques em múltiplas etapas do
  relatório 2025–2026, que subiram de 10% para 28% da fraude de
  identidade);
- `dormant_reactivation` — conta dormente reativada com valor alto
  (sinal comportamental clássico de ATO).

## O que deliberadamente não entrou

- Lista de países de risco: exigiria fonte oficial atualizada e criaria
  viés geográfico; a regra usa só o desvio do perfil da conta.
- Sinais de anonimato em cripto (mixers, moedas privadas): fora do
  escopo de um detector sobre transações sintéticas genéricas.
- Qualquer parâmetro vindo de relatório atrás de cadastro ou de dado não
  público.

## Pesos

Os pesos em `rules.json` são heurísticos de triagem, escolhidos para que
sinais fortes isolados (teste de cartão, fracionamento) e combinações de
sinais médios (valor fora do perfil + beneficiário novo) entrem na fila
de revisão, enquanto um sinal fraco isolado (horário, dispositivo novo)
apenas registre monitoramento. Não são probabilidades nem derivam de
regressão sobre dados reais — não há dados reais neste projeto.
