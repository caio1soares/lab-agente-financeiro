# Base de Conhecimento

## Dados Utilizados

| Arquivo | Formato | Registros | Utilização no Agente |
|---|---|---|---|
| `transacoes.csv` | CSV | 45 transações (3 meses) | Análise de gastos, extrato, categorização |
| `historico_atendimento.csv` | CSV | 10 atendimentos | Contextualizar interações anteriores |
| `perfil_investidor.json` | JSON | 1 perfil completo | Personalizar recomendações, acompanhar metas |
| `produtos_financeiros.json` | JSON | 5 produtos | Base para recomendações de investimento |

---

## Adaptações nos Dados

Os dados foram **expandidos e personalizados** em relação aos fornecidos no template:

1. **Transações**: Ampliadas de 10 para 45 registros (3 meses completos: out/nov/dez 2025), com categorias diversas e valores realistas para um desenvolvedor de 26 anos.

2. **Perfil do Investidor**: Adaptado para refletir "Caio Soares, 26 anos, Desenvolvedor Júnior" — com investimentos distribuídos entre Tesouro Selic, CDB e Poupança, metas de reserva de emergência e viagem.

3. **Produtos Financeiros**: Enriquecidos com campos adicionais: `liquidez`, `imposto_renda`, `vantagens` e `desvantagens` — essencial para respostas detalhadas e anti-alucinação.

4. **Histórico de Atendimento**: Expandido para 10 interações que mostram evolução do cliente ao longo do tempo.

---

## Estratégia de Integração

### Como os dados são carregados?

Os dados são carregados **uma única vez** no início da sessão usando `@st.cache_data` do Streamlit:

```python
@st.cache_data
def carregar_transacoes():
    df = pd.read_csv("data/transacoes.csv")
    df["data"] = pd.to_datetime(df["data"])
    return df
```

Isso garante:
- ⚡ Performance — dados não são relidos a cada interação
- 🔒 Consistência — mesmos dados durante toda a sessão
- 📊 Tipagem correta — datas como datetime, valores como float

### Como os dados são usados no prompt?

Os dados são **processados e formatados** antes de serem incluídos no System Prompt:

```mermaid
flowchart LR
    A["📁 CSV/JSON"] -->|Carrega| B["🐼 Pandas\nDataFrame"]
    B -->|Processa| C["📊 Resumo\nFinanceiro"]
    C -->|Formata| D["📝 Contexto\nTextual"]
    D -->|Injeta no| E["🤖 System\nPrompt"]

    style A fill:#667eea,stroke:#333,color:#fff
    style E fill:#10b981,stroke:#333,color:#fff
```

O contexto inclui:
- Dados pessoais do cliente (nome, perfil, renda)
- Investimentos atuais com valores
- Metas financeiras com progresso
- Resumo financeiro calculado (entradas, saídas, saldo, médias)
- Gastos detalhados por categoria
- Últimas 10 transações
- Lista completa de produtos com todas as características

---

## Exemplo de Contexto Montado

```
═══ DADOS DO CLIENTE ═══
Nome: Caio Soares
Idade: 26 anos
Profissão: Desenvolvedor Júnior
Renda mensal: R$4.500,00
Perfil de investidor: moderado
Patrimônio total: R$8.500,00
Reserva de emergência atual: R$6.000,00

═══ INVESTIMENTOS ATUAIS ═══
  - Tesouro Selic: R$4.000,00
  - Cdb Liquidez Diaria: R$2.000,00
  - Poupanca: R$2.500,00

═══ METAS FINANCEIRAS ═══
  - Completar reserva de emergência: Ter 3 meses de gastos guardados
    Necessário: R$13.500,00 | Atual: R$6.000,00 | Prazo: 2026-06

═══ RESUMO FINANCEIRO (ÚLTIMOS 3 MESES) ═══
Total de entradas: R$14.300,00
Total de saídas: R$5.757,20
Média mensal de gastos: R$1.919,07

═══ GASTOS POR CATEGORIA ═══
  - moradia: R$2.853,70
  - alimentacao: R$1.765,50
  - transporte: R$715,50
  ...

═══ PRODUTOS FINANCEIROS DISPONÍVEIS ═══
  - Tesouro Selic | Risco: baixo | Rentabilidade: 100% da Selic
  - CDB Liquidez Diária | Risco: baixo | Rentabilidade: 102% do CDI
  ...
```
