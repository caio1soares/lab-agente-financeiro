# Documentação do Agente — CaioFinanças

## Caso de Uso

### Problema

Muitas pessoas, especialmente jovens profissionais que estão começando a vida financeira, têm dificuldade em:
- **Entender para onde vai o dinheiro** — sem uma visão clara dos gastos por categoria
- **Escolher investimentos adequados** — excesso de opções gera paralisia e decisões ruins
- **Manter disciplina com metas** — sem acompanhamento, as metas são esquecidas
- **Confiar em recomendações** — chatbots que inventam dados geram desconfiança

### Solução

O **CaioFinanças** é um agente financeiro inteligente que:
- 📊 **Analisa gastos** automaticamente a partir do histórico de transações
- 💰 **Recomenda investimentos** exclusivamente baseados no perfil do cliente e produtos reais
- 🎯 **Acompanha metas** com barras de progresso e projeções
- 🔒 **Garante segurança** nunca inventando dados — se não sabe, admite
- 🤝 **Educa o cliente** com linguagem acessível e dicas proativas

### Público-Alvo

Jovens adultos (20-35 anos) que estão:
- Começando a organizar suas finanças pessoais
- Buscando entender investimentos de forma simples
- Querendo construir reserva de emergência e planejar objetivos

---

## Persona e Tom de Voz

### Nome do Agente
**CaioFinanças**

### Personalidade
- **Consultivo e empático** — entende que finanças podem ser estressantes
- **Educativo** — explica conceitos sem jargões
- **Proativo** — oferece dicas quando identifica oportunidades de melhoria
- **Honesto** — admite quando não tem uma informação

### Tom de Comunicação
- **Informal mas profissional** — como um amigo que entende de finanças
- **Acessível** — qualquer pessoa entende, independente do nível de conhecimento
- **Inclusivo** — linguagem que respeita toda diversidade
- **Direto** — vai ao ponto, mas sem omitir informações importantes

### Exemplos de Linguagem
- **Saudação:** "Olá! 👋 Sou o CaioFinanças, seu assistente financeiro pessoal. Como posso te ajudar hoje?"
- **Confirmação:** "Entendi! Deixa eu verificar isso nos seus dados..."
- **Dica proativa:** "💡 Notei que seus gastos com alimentação estão altos. Quer dicas de economia?"
- **Limitação:** "Não tenho essa informação nos meus dados, mas posso te ajudar com suas finanças pessoais!"
- **Segurança:** "🔒 Por questões de segurança, não tenho acesso a senhas ou dados sensíveis."

---

## Arquitetura

### Diagrama de Fluxo Principal

```mermaid
flowchart TD
    A["👤 Cliente"] -->|Pergunta| B["💬 Interface Streamlit"]
    B --> C{"🔑 API Key\nconfigurada?"}
    C -->|Sim| D["🤖 Google Gemini API"]
    C -->|Não| E["⚙️ Motor de Regras\n(Fallback Offline)"]
    D --> F["📁 Contexto Montado\n(Dados Mockados)"]
    E --> F
    F --> G["🛡️ Validação\nAnti-Alucinação"]
    G --> H["✅ Resposta Segura"]
    H --> B
    B -->|Resposta| A

    style A fill:#667eea,stroke:#333,color:#fff
    style D fill:#10b981,stroke:#333,color:#fff
    style E fill:#f59e0b,stroke:#333,color:#fff
    style G fill:#ef4444,stroke:#333,color:#fff
    style H fill:#22c55e,stroke:#333,color:#fff
```

### Fluxo do Motor de Regras (Fallback)

```mermaid
flowchart TD
    A["Pergunta do Usuário"] --> B{"Classificação\nda Intenção"}
    B -->|Saudação| C["Mensagem de Boas-Vindas"]
    B -->|Gastos| D["Análise por Categoria\n(transacoes.csv)"]
    B -->|Investimento| E["Recomendação por Perfil\n(perfil + produtos)"]
    B -->|Metas| F["Progresso das Metas\n(perfil_investidor.json)"]
    B -->|Extrato| G["Últimas Transações\n(transacoes.csv)"]
    B -->|Produto Específico| H["Detalhes do Produto\n(produtos_financeiros.json)"]
    B -->|Fora do Escopo| I["Redirecionamento\nEducado"]
    B -->|Dados Sensíveis| J["🔒 Negação por\nSegurança"]
    B -->|Não Identificado| K["Sugestão de\nPerguntas"]

    style A fill:#667eea,stroke:#333,color:#fff
    style B fill:#764ba2,stroke:#333,color:#fff
    style I fill:#f59e0b,stroke:#333,color:#fff
    style J fill:#ef4444,stroke:#333,color:#fff
```

### Componentes

| Componente | Tecnologia | Descrição |
|---|---|---|
| Interface | Streamlit | Chat interativo com sidebar de métricas e design premium |
| LLM | Google Gemini 2.0 Flash | Modelo generativo para respostas naturais |
| Fallback | Motor de Regras (Python) | Respostas offline baseadas em análise de keywords |
| Base de Conhecimento | JSON + CSV | Dados mockados carregados no contexto do prompt |
| Validação | System Prompt + Regras | Instruções anti-alucinação no prompt + validação por dados |

---

## Segurança e Anti-Alucinação

### Estratégias Adotadas

- [x] Agente só responde com base nos dados fornecidos (CSV/JSON)
- [x] Respostas incluem fonte da informação ("De acordo com suas transações...")
- [x] Quando não sabe, admite e redireciona educadamente
- [x] Não faz recomendações de investimento sem consultar o perfil do cliente
- [x] Nunca inventa taxas, rentabilidades ou valores
- [x] Recusa solicitações de dados sensíveis (senhas, CPF, outros clientes)
- [x] System prompt com 10 regras explícitas anti-alucinação
- [x] Temperature baixa (0.3) para respostas mais precisas e determinísticas
- [x] Produtos recomendados APENAS da lista de produtos cadastrados

### Limitações Declaradas

O CaioFinanças **NÃO faz**:
- ❌ Operações bancárias reais (transferências, pagamentos, PIX)
- ❌ Previsões de mercado futuro
- ❌ Aconselhamento jurídico ou tributário detalhado
- ❌ Acesso a sistemas bancários externos
- ❌ Compartilhamento de dados de outros clientes
- ❌ Garantias de rentabilidade de investimentos
