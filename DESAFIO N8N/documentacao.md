# Resumo avisos e-mail da faculdade — automação com n8n

**Atividade:** Atividade n8n — Desafio Richas (trilha IA e Dados, Instituto Caldeira — Geração Caldeira)
**Autor:** Leonardo Longaray
**Workflow no n8n:** "Resumo avisos e-mail da faculdade" (`skxpITzPrBQuaVTT`)
**Instância n8n:** `https://gc-n8n.zncnif.easypanel.host` (n8n 2.21.0)
**Data desta documentação:** 08/12/2026
**Código do fluxo:** [`workflow.json`](./workflow.json) (exportação JSON do n8n)
**Prints:** [`prints/`](./prints/)

> ⚠️ **Status honesto (leia antes de avaliar):** o fluxo está **montado e salvo, mas NÃO está funcional nem em produção** até esta data.
> Ele nunca foi executado (zero execuções registradas), está **inativo** (`active: false` no JSON exportado),
> o nó do Gmail **não tem credencial** e **não existe nó de envio** — hoje o resumo não chega a lugar nenhum.
> As pendências exatas estão na seção [Limitações e pendências](#limitações-e-pendências).
> Esta documentação descreve o que foi construído, o que foi validado e o que falta — sem maquiar o estado real.

---

## 1. O problema

O Leo cursa Análise e Desenvolvimento de Sistemas (ADS) no IFRS — Campus Canoas e recebe
os avisos da faculdade por e-mail, no endereço institucional (`2026022721@aluno.canoas.ifrs.edu.br`):
datas de provas, prazos de entrega, rematrículas, comunicados da coordenação, entre outros.

Na prática, esses avisos se perdiam no meio da caixa de entrada: ele não abria o e-mail
institucional todos os dias e só descobria prazos importantes em cima da hora — ou depois
que já tinham passado. Exemplos reais que motivaram o projeto: a recuperação de Matemática
e avisos de avaliação que só apareceram quando ele foi checar o e-mail por outro motivo.

**Objetivo da automação:** todo dia, de manhã, buscar os e-mails não lidos da faculdade
recebidos nas últimas 24 horas e gerar um resumo curto, em português, com remetente,
assunto, prazo/data e ação necessária — para o Leo ver em segundos se há algo urgente,
sem precisar vasculhar a caixa de entrada.

---

## 2. A solução — visão geral

Um workflow no n8n que roda **uma vez por dia, às 7h00**, lê os e-mails recentes da
faculdade e usa IA (Groq) para resumi-los:

```mermaid
flowchart LR
    A[Schedule Trigger<br/>diário, 7h00] --> B[Gmail — Get many messages<br/>não lidos, últimas 24h, máx. 50]
    B --> C[AI Agent<br/>resume os avisos em pt-BR]
    D[Groq Chat Model<br/>openai/gpt-oss-120b] -.->|chat model| C
```

| Etapa | Nó | O que faz |
|---|---|---|
| 1 | Schedule Trigger | Dispara o fluxo todo dia às 7h00 |
| 2 | Get many messages (Gmail) | Busca os e-mails não lidos da faculdade das últimas 24h (máx. 50) |
| 3 | AI Agent (+ Groq Chat Model) | Resume cada aviso em 1–2 linhas, com remetente, assunto e prazo/data |

**Saída esperada:** um resumo em pt-BR. Se não houver nenhum aviso novo, a saída é
exatamente: `Nenhum aviso novo nas últimas 24 horas.`

> 🔴 **Falta o último passo:** hoje o fluxo termina no AI Agent. Não há nó de envio
> (e-mail, Telegram, WhatsApp etc.), então o resumo gerado não é entregue a ninguém.
> Ver [Limitações e pendências](#limitações-e-pendências).

---

## 3. O fluxo nó por nó

### 3.1 Schedule Trigger — o gatilho diário

- **Tipo:** `n8n-nodes-base.scheduleTrigger` (v1.3)
- **Configuração:** intervalo em dias (`Days`, a cada `1` dia), às **7h00** (minuto `0`)
- **Print:** [`prints/02-schedule-trigger.png`](./prints/02-schedule-trigger.png)

⚠️ **Fuso horário errado (pendência):** o fuso do workflow está como
`Default - America/New York` (padrão da instância) — ver
[`prints/07-settings-timezone.png`](./prints/07-settings-timezone.png).
Com esse fuso, o gatilho das 7h00 dispara **às 9h00 em Brasília**. O correto para o
objetivo (resumo logo cedo) é trocar o fuso do workflow para `America/Sao_Paulo`.

### 3.2 Get many messages — busca dos e-mails (Gmail)

- **Tipo:** `n8n-nodes-base.gmail` (v2.2)
- **Recurso:** Message — **Operação:** Get Many
- **Limite:** 50 mensagens
- **Simplify:** ativado (a saída vem simplificada, com `From`, `Subject`, `snippet` etc.)
- **Filtros:**
  - `readStatus = unread` — somente e-mails **não lidos**
  - `receivedAfter = {{ $now.minus(1, 'days').toISO() }}` — somente recebidos nas **últimas 24 horas**
- **Print:** [`prints/03-gmail-get-many-messages.png`](./prints/03-gmail-get-many-messages.png)

🔴 **Sem credencial (pendência crítica):** o nó está sem nenhuma credencial do Gmail
anexada (no print aparece o botão "Set up credentials" e, no JSON exportado, o nó não
tem bloco `credentials`). Sem o OAuth do Gmail da faculdade, o nó não consegue buscar
nada. Para criar a credencial é preciso: projeto no Google Cloud com a Gmail API ativada,
tela de consentimento externa, o e-mail institucional como usuário de teste e o Client
ID/Secret copiados para o n8n.

### 3.3 AI Agent — o resumo com IA

- **Tipo:** `@n8n/n8n-nodes-langchain.agent` (v3.1)
- **Prompt (texto exato, definido no nó):**

> Você receberá avisos da faculdade vindos por e-mail (campos From/remetente,
> Subject/assunto, snippet e corpo quando disponível). Resuma em português
> brasileiro (pt-BR) cada aviso em 1-2 linhas, informando remetente, assunto e
> prazo/data quando houver. Se não houver avisos, escreva: Nenhum aviso novo
> nas últimas 24 horas. Não invente prazos nem informações que não estejam no e-mail.

- **Regras embutidas no prompt:** resumir em pt-BR; trazer remetente, assunto e
  prazo/data; **não inventar** prazos nem informações que não estejam no e-mail;
  se não houver avisos, responder com a frase exata acima.
- **Print:** [`prints/04-ai-agent.png`](./prints/04-ai-agent.png)

### 3.4 Groq Chat Model — o modelo de linguagem

- **Tipo:** `@n8n/n8n-nodes-langchain.lmChatGroq` (v1)
- **Modelo:** `openai/gpt-oss-120b` (fixo)
- **Credencial:** `Groq n8n-gpt-oss-120b` — anexada ao nó, com teste de conexão aprovado
  em 07/12/2026
- **Ligação:** conectado ao AI Agent como *Chat Model*
- **Print:** [`prints/05-groq-chat-model.png`](./prints/05-groq-chat-model.png)

---

## 4. Credenciais e contas

| Credencial | Status | Conta / detalhe |
|---|---|---|
| Groq (`Groq n8n-gpt-oss-120b`) | ✅ Criada e testada (07/12/2026) | Modelo `openai/gpt-oss-120b`. A chave **não** está neste repositório — fica só no cofre de credenciais do n8n |
| Gmail (faculdade) | 🔴 **Falta criar** | OAuth do Gmail para `2026022721@aluno.canoas.ifrs.edu.br`. Exige projeto no Google Cloud + Gmail API + tela de consentimento |

> **Segurança:** nenhuma chave, token ou segredo está commitado neste repositório.
> O `workflow.json` contém apenas o nome da credencial Groq (`Groq n8n-gpt-oss-120b`)
> e o ID interno dela no n8n — nenhum valor secreto.

---

## 5. Como importar e executar o fluxo

1. No n8n, vá em **Workflows → Import from File** e selecione o arquivo
   [`workflow.json`](./workflow.json) desta pasta.
2. Crie a credencial **OAuth do Gmail** (conta da faculdade) e anexe ao nó
   **Get many messages**.
3. Confira a credencial **Groq** no nó **Groq Chat Model** (ou crie uma com sua
   própria chave e selecione o modelo `openai/gpt-oss-120b`).
4. Em **Settings** do workflow, troque o **Timezone** para `America/Sao_Paulo`.
5. Adicione um nó de envio após o **AI Agent** (ex.: Gmail — Send, Telegram ou
   outro canal de sua preferência) para receber o resumo.
6. Clique em **Execute workflow** para um teste manual e confira a saída do
   AI Agent.
7. Se o teste passar, clique em **Publish** (ativar) para o fluxo rodar todo dia às 7h00.

---

## 6. Validação — o que foi testado e o que NÃO foi

| Item | Status | Evidência |
|---|---|---|
| Estrutura do fluxo (nós e conexões) | ✅ Verificado | `workflow.json` e prints do canvas e de cada nó |
| Gatilho diário às 7h00 | ✅ Verificado (configuração) | `prints/02-schedule-trigger.png` — mas o fuso está errado (ver §7) |
| Credencial Groq + modelo `openai/gpt-oss-120b` | ✅ Testado | Teste de conexão aprovado no n8n em 07/12/2026 |
| Busca de e-mails (nó Gmail) | 🔴 **Não testado** | Sem credencial do Gmail; nó nunca executou |
| Resumo gerado pelo AI Agent | 🔴 **Não testado** | Nenhuma execução; não há saída real para conferir |
| Execução completa de ponta a ponta | 🔴 **Não testado** | Aba Executions vazia — [`prints/06-executions.png`](./prints/06-executions.png) ("No executions found") |
| Envio do resumo | 🔴 **Não existe** | Não há nó de envio no fluxo |
| Ativação / produção | 🔴 **Inativo** | `active: false` no `workflow.json`; botão **Publish** ainda disponível no editor (o fluxo nunca foi publicado) |

**Resumo da validação:** a lógica foi validada por leitura (configurações, prompt e
conexões conferidos nó por nó), mas **não houve nenhuma execução real**. A lógica
só estará validada de fato após a primeira execução de teste com e-mails reais.

---

## 7. Limitações e pendências

1. 🔴 **Credencial do Gmail da faculdade não criada** — sem ela, o nó de busca
   não funciona. É o maior bloqueio do projeto.
2. 🔴 **Fuso horário errado** — o workflow está em `America/New_York` e dispara
   às 9h00 em Brasília, não às 7h00. Corrigir para `America/Sao_Paulo`.
3. 🔴 **Não há nó de envio** — o resumo é gerado e não vai para lugar nenhum.
   Falta escolher o canal (e-mail, Telegram etc.) e adicionar o nó.
4. 🔴 **Workflow inativo e sem nenhuma execução** — nunca foi publicado nem
   testado de ponta a ponta. Não pode ser descrito como "em produção".
5. 🟡 **Print do canvas incompleto** — o print do canvas
   ([`prints/01-canvas-workflow.png`](./prints/01-canvas-workflow.png)) saiu com
   os nós fora da área visível (canvas deslocado no momento da captura). O fluxo
   completo está no diagrama da seção 2 e no `workflow.json`; recomenda-se tirar
   um novo print com zoom ajustado ("zoom to fit") antes da entrega final.
6. 🟡 **Filtro de busca amplo** — o nó do Gmail busca todos os não lidos das
   últimas 24h, sem filtro de remetente/pasta. E-mails pessoais na conta da
   faculdade também entrariam no resumo (o prompt orienta a IA a ignorar o que
   não for aviso, mas um filtro por remetente seria mais robusto).

---

## 8. Próximos passos

1. Criar a credencial OAuth do Gmail da faculdade e anexar ao nó **Get many messages**.
2. Corrigir o fuso do workflow para `America/Sao_Paulo`.
3. Adicionar o nó de envio do resumo e escolher o canal de entrega.
4. Executar o fluxo manualmente e conferir a saída com e-mails reais (validar o resumo).
5. Publicar (ativar) o workflow e acompanhar as primeiras execuções diárias.
6. Retirar um novo print do canvas com todos os nós visíveis.
7. Atualizar esta documentação com o resultado do primeiro teste real.

---

## 9. Prints da automação

| Print | Conteúdo |
|---|---|
| [`01-canvas-workflow.png`](./prints/01-canvas-workflow.png) | Canvas do workflow (⚠️ enquadramento parcial — nós fora da área visível na captura) |
| [`02-schedule-trigger.png`](./prints/02-schedule-trigger.png) | Schedule Trigger — diário, 7h00 |
| [`03-gmail-get-many-messages.png`](./prints/03-gmail-get-many-messages.png) | Gmail — Get Many, limite 50, só não lidos, últimas 24h, **sem credencial** |
| [`04-ai-agent.png`](./prints/04-ai-agent.png) | AI Agent — prompt de resumo em pt-BR |
| [`05-groq-chat-model.png`](./prints/05-groq-chat-model.png) | Groq Chat Model — `openai/gpt-oss-120b`, credencial anexada |
| [`06-executions.png`](./prints/06-executions.png) | Aba Executions — nenhuma execução registrada |
| [`07-settings-timezone.png`](./prints/07-settings-timezone.png) | Settings — fuso `Default - America/New York` |

---

## 10. Arquivos desta entrega

```
DESAFIO N8N/
├── README.md            # Visão curta da pasta
├── documentacao.md      # Este arquivo — documentação descritiva do problema e do fluxo
├── workflow.json        # Código completo do fluxo (exportação JSON do n8n)
└── prints/
    ├── 01-canvas-workflow.png
    ├── 02-schedule-trigger.png
    ├── 03-gmail-get-many-messages.png
    ├── 04-ai-agent.png
    ├── 05-groq-chat-model.png
    ├── 06-executions.png
    └── 07-settings-timezone.png
```

**Atividade:** Atividade n8n — Desafio Richas (Instituto Caldeira, trilha IA e Dados).
Prazo original: 22/11/2026 às 23:59 (entrega em atraso — nada enviado à plataforma até 08/12/2026).
