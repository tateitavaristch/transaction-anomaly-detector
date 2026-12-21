# Fila de alertas — anomalias transacionais (dados sintéticos)

Transações analisadas: **385** · alertas na fila: **19** · regras v1.0.0

> Score é soma de pesos heurísticos de triagem, não probabilidade. Cada alerta exige revisão humana; explicações legítimas possíveis acompanham cada regra disparada.

## tx-000362 — score 95 (alto)

- Conta: `acct-0010` · 2026-03-09 10:23 · valor 12957.29
- Recomendação: Revisão humana prioritária antes de liberar; considerar retenção manual conforme política interna. Nunca bloquear só pelo score.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 12957.29 é 45.4x a mediana histórica da conta (285.62). |
| Beneficiário novo com valor relevante (`new_beneficiary_large`) | 20 | beneficiário ben-novo-0 nunca recebeu da conta e o valor 12957.29 supera 3x a mediana (285.62). |
| Entrada e saída rápidas (padrão de conta mula / abuso de bônus) (`rapid_in_out`) | 30 | saída de 12957.29 apenas 58 min após depósito de 13574.52 (95% do valor). |
| Conta nova movimentando valor alto (`new_account_high_value`) | 20 | conta com 2 dia(s) movimentando 12957.29 (limiar 5000). |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.
- **new_beneficiary_large** — fonte: Padrão típico de tomada de conta (ATO, 19% da fraude de terceira parte) e de engenharia social (16%) — Sumsub Identity Fraud Report 2025-2026: https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: primeiro pagamento a um fornecedor legítimo; empréstimo ou ajuda a familiar.
- **rapid_in_out** — fonte: Depósito e saque rápidos, sobretudo em conta nova, são red flag do guia de monitoramento da Sumsub/FATF; mulas de dinheiro são 11% da fraude de primeira parte e abuso de bônus foi citado por 63,8% dos operadores de iGaming (Sumsub, 2025): https://sumsub.com/blog/how-to-handle-transaction-monitoring/ e https://sumsub.com/igaming-report-2025/ Explicações legítimas possíveis: transferência entre contas próprias; arrependimento de depósito e saque imediato.
- **new_account_high_value** — fonte: Depósito é a etapa mais atacada no iGaming (41,9% dos operadores) e conta recém-criada com movimentação intensa é red flag do guia Sumsub/FATF: https://sumsub.com/igaming-report-2025/ Explicações legítimas possíveis: cliente novo transferindo o saldo de outro banco; recebimento de venda de bem logo após abrir a conta.

## tx-000371 — score 95 (alto)

- Conta: `acct-0004` · 2026-03-11 02:43 · valor 10326.85
- Recomendação: Revisão humana prioritária antes de liberar; considerar retenção manual conforme política interna. Nunca bloquear só pelo score.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 10326.85 é 16.9x a mediana histórica da conta (611.52). |
| Horário atípico para a conta (madrugada nunca usada) (`unusual_hour`) | 15 | transação às 02h; a conta nunca movimentou nesse horário em 30 transações anteriores. |
| País nunca visto no histórico da conta (`unusual_location`) | 20 | país US nunca visto; histórico só em BR. |
| Beneficiário novo com valor relevante (`new_beneficiary_large`) | 20 | beneficiário ben-novo-2 nunca recebeu da conta e o valor 10326.85 supera 3x a mediana (611.52). |
| Dispositivo nunca visto na conta (`new_device`) | 15 | dispositivo dev-desconhecido-2 nunca usado pela conta (histórico: dev-0004). |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.
- **unusual_hour** — fonte: Fraudadores preferem atacar entre 4h e 8h, quando equipes de compliance estão offline (Sumsub iGaming Report 2025): https://sumsub.com/igaming-report-2025/ Explicações legítimas possíveis: viagem com fuso diferente; trabalho noturno eventual; emergência familiar.
- **unusual_location** — fonte: Risco geográfico e mudança abrupta de localização como red flags — guia de monitoramento transacional da Sumsub/FATF: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: viagem internacional; mudança de residência; compra em site estrangeiro.
- **new_beneficiary_large** — fonte: Padrão típico de tomada de conta (ATO, 19% da fraude de terceira parte) e de engenharia social (16%) — Sumsub Identity Fraud Report 2025-2026: https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: primeiro pagamento a um fornecedor legítimo; empréstimo ou ajuda a familiar.
- **new_device** — fonte: Mudança abrupta de dispositivo/telemetria é sinal de ataques em múltiplas etapas e de tomada de conta (Sumsub Identity Fraud Report 2025-2026): https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: troca de celular; acesso pelo computador de outra pessoa da família; navegador novo.

## tx-000385 — score 95 (alto)

- Conta: `acct-0009` · 2026-03-11 10:37 · valor 11803.11
- Recomendação: Revisão humana prioritária antes de liberar; considerar retenção manual conforme política interna. Nunca bloquear só pelo score.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 11803.11 é 74.2x a mediana histórica da conta (159.12). |
| Beneficiário novo com valor relevante (`new_beneficiary_large`) | 20 | beneficiário ben-novo-5 nunca recebeu da conta e o valor 11803.11 supera 3x a mediana (159.12). |
| Entrada e saída rápidas (padrão de conta mula / abuso de bônus) (`rapid_in_out`) | 30 | saída de 11803.11 apenas 61 min após depósito de 12097.25 (98% do valor). |
| Conta nova movimentando valor alto (`new_account_high_value`) | 20 | conta com 5 dia(s) movimentando 11803.11 (limiar 5000). |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.
- **new_beneficiary_large** — fonte: Padrão típico de tomada de conta (ATO, 19% da fraude de terceira parte) e de engenharia social (16%) — Sumsub Identity Fraud Report 2025-2026: https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: primeiro pagamento a um fornecedor legítimo; empréstimo ou ajuda a familiar.
- **rapid_in_out** — fonte: Depósito e saque rápidos, sobretudo em conta nova, são red flag do guia de monitoramento da Sumsub/FATF; mulas de dinheiro são 11% da fraude de primeira parte e abuso de bônus foi citado por 63,8% dos operadores de iGaming (Sumsub, 2025): https://sumsub.com/blog/how-to-handle-transaction-monitoring/ e https://sumsub.com/igaming-report-2025/ Explicações legítimas possíveis: transferência entre contas próprias; arrependimento de depósito e saque imediato.
- **new_account_high_value** — fonte: Depósito é a etapa mais atacada no iGaming (41,9% dos operadores) e conta recém-criada com movimentação intensa é red flag do guia Sumsub/FATF: https://sumsub.com/igaming-report-2025/ Explicações legítimas possíveis: cliente novo transferindo o saldo de outro banco; recebimento de venda de bem logo após abrir a conta.

## tx-000368 — score 70 (alto)

- Conta: `acct-0012` · 2026-03-09 16:31 · valor 1.93
- Recomendação: Revisão humana prioritária antes de liberar; considerar retenção manual conforme política interna. Nunca bloquear só pelo score.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 5 transações da conta em 60 min (limiar: 5). |
| Teste de cartão: microtransações repetidas (`card_testing`) | 40 | 5 pagamentos de cartão de até 5.00 em 30 min. |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.
- **card_testing** — fonte: Teste de cartão é 17% da fraude de terceira parte (Sumsub Identity Fraud Report 2025-2026): https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: assinaturas e microcompras legítimas em sequência; validações de cadastro em serviços.

## tx-000367 — score 70 (alto)

- Conta: `acct-0012` · 2026-03-09 16:37 · valor 4.76
- Recomendação: Revisão humana prioritária antes de liberar; considerar retenção manual conforme política interna. Nunca bloquear só pelo score.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 6 transações da conta em 60 min (limiar: 5). |
| Teste de cartão: microtransações repetidas (`card_testing`) | 40 | 6 pagamentos de cartão de até 5.00 em 30 min. |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.
- **card_testing** — fonte: Teste de cartão é 17% da fraude de terceira parte (Sumsub Identity Fraud Report 2025-2026): https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: assinaturas e microcompras legítimas em sequência; validações de cadastro em serviços.

## tx-000369 — score 70 (alto)

- Conta: `acct-0012` · 2026-03-09 16:39 · valor 4.09
- Recomendação: Revisão humana prioritária antes de liberar; considerar retenção manual conforme política interna. Nunca bloquear só pelo score.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 7 transações da conta em 60 min (limiar: 5). |
| Teste de cartão: microtransações repetidas (`card_testing`) | 40 | 7 pagamentos de cartão de até 5.00 em 30 min. |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.
- **card_testing** — fonte: Teste de cartão é 17% da fraude de terceira parte (Sumsub Identity Fraud Report 2025-2026): https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: assinaturas e microcompras legítimas em sequência; validações de cadastro em serviços.

## tx-000370 — score 70 (alto)

- Conta: `acct-0012` · 2026-03-09 16:49 · valor 2.11
- Recomendação: Revisão humana prioritária antes de liberar; considerar retenção manual conforme política interna. Nunca bloquear só pelo score.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 8 transações da conta em 60 min (limiar: 5). |
| Teste de cartão: microtransações repetidas (`card_testing`) | 40 | 8 pagamentos de cartão de até 5.00 em 30 min. |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.
- **card_testing** — fonte: Teste de cartão é 17% da fraude de terceira parte (Sumsub Identity Fraud Report 2025-2026): https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: assinaturas e microcompras legítimas em sequência; validações de cadastro em serviços.

## tx-000374 — score 60 (médio)

- Conta: `acct-0008` · 2026-03-12 22:45 · valor 8599.33
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 8599.33 é 12.8x a mediana histórica da conta (670.38). |
| Fracionamento aparente logo abaixo de limite (`structuring`) | 35 | 3 transações entre 8000 e 10000 em 24h, somando 27425.92 — padrão compatível com fracionamento. |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.
- **structuring** — fonte: Transações estruturadas logo abaixo de limites de reporte são red flag clássica de lavagem de dinheiro na orientação do FATF/GAFI citada pelo guia AML da Sumsub: https://sumsub.com/blog/crypto-aml-guide/ Explicações legítimas possíveis: limite diário do próprio banco forçando a divisão; parcelas contratuais de valor parecido.

## tx-000361 — score 45 (médio)

- Conta: `acct-0010` · 2026-03-09 09:25 · valor 13574.52
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 13574.52 é 47.5x a mediana histórica da conta (285.62). |
| Conta nova movimentando valor alto (`new_account_high_value`) | 20 | conta com 2 dia(s) movimentando 13574.52 (limiar 5000). |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.
- **new_account_high_value** — fonte: Depósito é a etapa mais atacada no iGaming (41,9% dos operadores) e conta recém-criada com movimentação intensa é red flag do guia Sumsub/FATF: https://sumsub.com/igaming-report-2025/ Explicações legítimas possíveis: cliente novo transferindo o saldo de outro banco; recebimento de venda de bem logo após abrir a conta.

## tx-000384 — score 45 (médio)

- Conta: `acct-0009` · 2026-03-11 09:36 · valor 12097.25
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 12097.25 é 76.0x a mediana histórica da conta (159.12). |
| Conta nova movimentando valor alto (`new_account_high_value`) | 20 | conta com 5 dia(s) movimentando 12097.25 (limiar 5000). |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.
- **new_account_high_value** — fonte: Depósito é a etapa mais atacada no iGaming (41,9% dos operadores) e conta recém-criada com movimentação intensa é red flag do guia Sumsub/FATF: https://sumsub.com/igaming-report-2025/ Explicações legítimas possíveis: cliente novo transferindo o saldo de outro banco; recebimento de venda de bem logo após abrir a conta.

## tx-000366 — score 40 (médio)

- Conta: `acct-0012` · 2026-03-09 16:30 · valor 1.78
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Teste de cartão: microtransações repetidas (`card_testing`) | 40 | 4 pagamentos de cartão de até 5.00 em 30 min. |

- **card_testing** — fonte: Teste de cartão é 17% da fraude de terceira parte (Sumsub Identity Fraud Report 2025-2026): https://sumsub.com/fraud-report-2025/ Explicações legítimas possíveis: assinaturas e microcompras legítimas em sequência; validações de cadastro em serviços.

## tx-000378 — score 30 (médio)

- Conta: `acct-0002` · 2026-03-12 16:05 · valor 580.55
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 5 transações da conta em 60 min (limiar: 5). |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.

## tx-000379 — score 30 (médio)

- Conta: `acct-0002` · 2026-03-12 16:06 · valor 691.14
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 6 transações da conta em 60 min (limiar: 5). |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.

## tx-000382 — score 30 (médio)

- Conta: `acct-0002` · 2026-03-12 16:11 · valor 660.32
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 7 transações da conta em 60 min (limiar: 5). |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.

## tx-000380 — score 30 (médio)

- Conta: `acct-0002` · 2026-03-12 16:20 · valor 615.67
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 8 transações da conta em 60 min (limiar: 5). |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.

## tx-000383 — score 30 (médio)

- Conta: `acct-0002` · 2026-03-12 16:22 · valor 316.44
- Recomendação: Fila de revisão humana: conferir evidências, histórico e contato por canal confiável.

| Regra | Peso | Evidência |
|---|---|---|
| Velocidade: muitas transações em janela curta (`velocity_count`) | 30 | 9 transações da conta em 60 min (limiar: 5). |

- **velocity_count** — fonte: Red flag de alta frequência em curto período — guia de monitoramento transacional da Sumsub, a partir de orientação do FATF/GAFI: https://sumsub.com/blog/how-to-handle-transaction-monitoring/ Explicações legítimas possíveis: pagamento de várias contas no mesmo dia; promoção ou vencimento concentrado.

## tx-000314 — score 25 (baixo)

- Conta: `acct-0011` · 2026-01-22 13:59 · valor 1206.16
- Recomendação: Monitorar: registrar o sinal e observar as próximas transações da conta.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 1206.16 é 5.2x a mediana histórica da conta (230.85). |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.

## tx-000372 — score 25 (baixo)

- Conta: `acct-0008` · 2026-03-12 16:45 · valor 9516.18
- Recomendação: Monitorar: registrar o sinal e observar as próximas transações da conta.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 9516.18 é 15.3x a mediana histórica da conta (623.12). |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.

## tx-000373 — score 25 (baixo)

- Conta: `acct-0008` · 2026-03-12 20:45 · valor 9310.41
- Recomendação: Monitorar: registrar o sinal e observar as próximas transações da conta.

| Regra | Peso | Evidência |
|---|---|---|
| Valor muito acima do perfil da conta (`amount_outlier`) | 25 | valor 9310.41 é 14.6x a mediana histórica da conta (637.75). |

- **amount_outlier** — fonte: Desvio do perfil esperado do cliente como sinal clássico de monitoramento contínuo pós-KYC — contexto: 76% das tentativas de fraude ocorrem depois do KYC (Sumsub Identity Fraud Report 2024): https://sumsub.com/fraud-report-2024/ Explicações legítimas possíveis: compra planejada de bem de maior valor; recebimento extraordinário seguido de pagamento.

