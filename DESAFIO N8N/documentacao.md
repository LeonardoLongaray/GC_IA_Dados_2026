# Resumo avisos e-mail da faculdade — automação com n8n

**Atividade:** Atividade n8n — Desafio Richas (trilha IA e Dados, Instituto Caldeira — Geração Caldeira)
**Autor:** Leonardo Longaray
**Workflow no n8n:** "Resumo avisos e-mail da faculdade" (`skxpITzPrBQuaVTT`)
**Instância n8n:** `https://gc-n8n.zncnif.easypanel.host` (n8n 2.21.0)
**Data desta documentação:** 08/12/2026 (atualizada após a conclusão do fluxo)
**Código do fluxo:** [`workflow.json`](./workflow.json) (exportação JSON do n8n)
**Prints:** [`prints/`](./prints/)

> ✅ **Status atual:** o fluxo está **completo, testado e publicado**. Ele está
> **ativo** (`active: true` no JSON exportado), com a credencial do Gmail da
> faculdade conectada e testada, nó de envio funcionando e **4 execuções
> bem-sucedidas em 08/12/2026**, com e-mails de resumo entregues de verdade.
> A única limitação conhecida está registrada na seção
> [Limitações](#7-limitações) — cada execução envia um e-mail por aviso encontrado.
> Nesta documentação eu descrevo o que construí, o que validei e o que ainda
> pode melhorar — sem maquiar o estado real.

---

## 1. O problema

Eu curso Análise e Desenvolvimento de Sistemas (ADS) no IFRS — Campus Canoas e recebo
os avisos da faculdade por e-mail, no meu endereço institucional
(`2026022721@aluno.canoas.ifrs.edu.br`): datas de provas, prazos de entrega,
rematrículas, comunicados da coordenação, entre outros.

Na prática, esses avisos se perdiam no meio da caixa de entrada: eu não abria o e-mail
institucional todos os dias e só descobria prazos importantes em cima da hora — ou depois
que já tinham passado. Exemplos reais que me motivaram: a recuperação de Matemática
e avisos de avaliação que só apareceram quando fui checar o e-mail por outro motivo.

**Objetivo da automação:** todo dia, de manhã, buscar os e-mails não lidos da faculdade
recebidos nas últimas 24 horas e gerar um resumo curto, em português, com remetente,
assunto, prazo/data e ação necessária — para eu ver em segundos se há algo urgente,
sem precisar vasculhar a caixa de entrada.

---

## 2. A solução — visão geral

Um workflow no n8n que roda **uma vez por dia, às 7h00 (horário de Brasília)**, lê os
e-mails recentes da faculdade, usa IA (Groq) para resumi-los e **envia o resumo por
e-mail para o meu Gmail pessoal**:

```mermaid
flowchart LR
    A[Schedule Trigger<br/>diário, 7h00] --> B[Gmail — Get many messages<br/>não lidos, últimas 24h]
    B --> C[AI Agent<br/>resume os avisos em pt-BR]
    D[Groq Chat Model<br/>openai/gpt-oss-120b] -.->|chat model| C
    C --> E[Gmail — Send a message<br/>resumo para o Gmail pessoal]
```

| Etapa | Nó | O que faz |
|---|---|---|
| 1 | Schedule Trigger | Dispara o fluxo todo dia às 7h00 (fuso `America/Sao_Paulo`) |
| 2 | Get many messages (Gmail) | Busca os e-mails não lidos da faculdade das últimas 24h |
| 3 | AI Agent (+ Groq Chat Model) | Resume os avisos em 1–2 linhas cada, com remetente, assunto e prazo/data |
| 4 | Send a message (Gmail) | Envia o resumo por e-mail para `leonardo.longaray.5@gmail.com` |

**Saída:** um e-mail com assunto `Resumo dos avisos da faculdade` e o resumo em pt-BR
no corpo. Se não houver nenhum aviso novo, a saída é exatamente:
`Nenhum aviso novo nas últimas 24 horas.`

---

## 3. O fluxo nó por nó

### 3.1 Schedule Trigger — o gatilho diário

- **Tipo:** `n8n-nodes-base.scheduleTrigger` (v1.3)
- **Configuração:** intervalo em dias (a cada `1` dia), às **7h00**
- **Fuso:** `America/Sao_Paulo` — corrigi em 08/12/2026 (antes estava em
  `America/New_York`, o que faria o gatilho disparar às 9h00 em Brasília).
  Ver [`prints/04-settings-timezone.png`](./prints/04-settings-timezone.png).

### 3.2 Get many messages — busca dos e-mails (Gmail)

- **Tipo:** `n8n-nodes-base.gmail` (v2.2)
- **Recurso:** Message — **Operação:** Get Many
- **Credencial:** `Gmail account 7` (OAuth2 do Gmail, conta da faculdade
  `2026022721@aluno.canoas.ifrs.edu.br`) — criei e conectei em 08/12/2026
- **Filtros:**
  - `readStatus = unread` — somente e-mails **não lidos**
  - `receivedAfter = {{ $now.minus(1, 'days').toISO() }}` — somente recebidos nas
    **últimas 24 horas**
- **Limite:** o JSON exportado não registra limite explícito (o nó usa o padrão).

### 3.3 AI Agent — o resumo com IA

- **Tipo:** `@n8n/n8n-nodes-langchain.agent` (v3.1)
- **Prompt em Expression (texto exato, definido no nó):**

```
Você receberá avisos da faculdade vindos por e-mail. Resuma em português brasileiro (pt-BR) cada aviso em 1-2 linhas, informando remetente, assunto, data/prazo e ação necessária quando houver. Ignore promoções, spam e e-mails pessoais ou que não sejam avisos da faculdade. Se não houver avisos da faculdade, responda exatamente: Nenhum aviso novo nas últimas 24 horas. Não invente prazos nem informações que não estejam no e-mail. E-mails recebidos: {{ $input.all().map(item => 'Remetente: ' + (item.json.From || '') + ' | Assunto: ' + (item.json.Subject || '') + ' | Data (internalDate): ' + (item.json.internalDate || '') + ' | Trecho/corpo (snippet): ' + (item.json.snippet || '')).join(' --- ') }}
```

- **Como funciona:** o prompt é uma *Expression* (começa com `=` no n8n). A primeira
  parte é a instrução fixa; a segunda parte monta, em tempo de execução, o texto com
  os dados reais de cada e-mail recebido — remetente (`From`), assunto (`Subject`),
  data (`internalDate`) e trecho (`snippet`) — separados por ` --- `. É isso que faz
  o resumo ser real e não genérico: a IA recebe o conteúdo dos e-mails dentro do
  próprio prompt. Na minha primeira versão o prompt era texto fixo, sem os dados dos
  e-mails — o agente não tinha o que resumir e pedia os detalhes de volta. Corrigi
  isso em 08/12/2026 e o resumo passou a funcionar.
- **Regras embutidas no prompt:** resumir em pt-BR; trazer remetente, assunto e
  prazo/data; **não inventar** prazos nem informações que não estejam no e-mail;
  ignorar promoções, spam e e-mails pessoais; se não houver avisos, responder com
  a frase exata acima.
- **Print:** [`prints/02-ai-agent-prompt.png`](./prints/02-ai-agent-prompt.png)

### 3.4 Groq Chat Model — o modelo de linguagem

- **Tipo:** `@n8n/n8n-nodes-langchain.lmChatGroq` (v1)
- **Modelo:** `openai/gpt-oss-120b` (fixo)
- **Credencial:** `Groq n8n-gpt-oss-120b` — anexada ao nó, com teste de conexão aprovado
  em 07/12/2026
- **Ligação:** conectado ao AI Agent como *Chat Model*
- **Print:** [`prints/06-groq-chat-model.png`](./prints/06-groq-chat-model.png)

### 3.5 Send a message — envio do resumo (Gmail)

- **Tipo:** `n8n-nodes-base.gmail` (v2.2)
- **Recurso:** Message — **Operação:** Send
- **Credencial:** `Gmail account 7` (a mesma do nó de busca — OAuth2 da conta da faculdade)
- **Destinatário:** `leonardo.longaray.5@gmail.com` (meu Gmail pessoal)
- **Assunto:** `Resumo dos avisos da faculdade`
- **Tipo de e-mail:** Text
- **Corpo (Expression):** `{{ $json.output }}` — o texto do resumo gerado pelo AI Agent
- **Print:** [`prints/03-gmail-send.png`](./prints/03-gmail-send.png)

---

## 4. Credenciais e contas

| Credencial | Status | Conta / detalhe |
|---|---|---|
| Groq (`Groq n8n-gpt-oss-120b`) | ✅ Criada e testada (07/12/2026) | Modelo `openai/gpt-oss-120b`. A chave **não** está neste repositório — fica só no cofre de credenciais do n8n |
| Gmail (`Gmail account 7`) | ✅ Criada, conectada e testada (08/12/2026) | OAuth2 do Gmail para `2026022721@aluno.canoas.ifrs.edu.br`. Criei com projeto próprio no Google Cloud (`n8n-gmail-faculdade`): Gmail API ativada, tela de consentimento OAuth externa (status Testando) com o e-mail institucional como usuário de teste, cliente OAuth do tipo Aplicativo da Web com a Redirect URL do n8n. Anexada aos dois nós do Gmail (busca e envio) |

> **Segurança:** nenhuma chave, token ou segredo está commitado neste repositório.
> O `workflow.json` contém apenas os nomes das credenciais (`Groq n8n-gpt-oss-120b`,
> `Gmail account 7`) e os IDs internos delas no n8n — nenhum valor secreto.
> O Client ID/Secret do OAuth também ficam só no cofre de credenciais do n8n.

---

## 5. Como importar e executar o fluxo

1. No n8n, vá em **Workflows → Import from File** e selecione o arquivo
   [`workflow.json`](./workflow.json) desta pasta.
2. Crie a credencial **OAuth do Gmail** (conta que será lida) e anexe aos nós
   **Get many messages** e **Send a message** — ou reutilize a credencial já
   existente na instância. Para criar do zero: projeto no Google Cloud com a
   Gmail API ativada, tela de consentimento externa, a conta lida como usuária
   de teste e o Client ID/Secret copiados para o n8n.
3. Confira a credencial **Groq** no nó **Groq Chat Model** (ou crie uma com sua
   própria chave e selecione o modelo `openai/gpt-oss-120b`).
4. Em **Settings** do workflow, confira o **Timezone** (`America/Sao_Paulo`) e o
   destinatário do nó **Send a message**.
5. Clique em **Execute workflow** para um teste manual e confira o e-mail de resumo
   recebido.
6. Se o teste passar, clique em **Publish** (ativar) para o fluxo rodar todo dia às 7h00.

---

## 6. Validação — o que foi testado

| Item | Status | Evidência |
|---|---|---|
| Estrutura do fluxo (nós e conexões) | ✅ Verificado | `workflow.json` e prints do canvas e de cada nó |
| Gatilho diário às 7h00, fuso `America/Sao_Paulo` | ✅ Verificado | `prints/04-settings-timezone.png` (Timezone: America/Sao Paulo) e `settings.timezone` no JSON |
| Credencial Groq + modelo `openai/gpt-oss-120b` | ✅ Testado | Teste de conexão aprovado no n8n em 07/12/2026 |
| Credencial Gmail da faculdade | ✅ Testado | Conexão aprovada em 08/12/2026; execuções reais buscaram e-mails da conta institucional |
| Busca de e-mails (nó Gmail) | ✅ Testado | Execuções de 08/12/2026 encontraram avisos reais na caixa institucional |
| Resumo gerado pelo AI Agent | ✅ Testado | Resumo verdadeiro gerado nas execuções — por exemplo, o convite do IFRS para o documentário "Marca D'Água" apareceu resumido com remetente, assunto e data |
| Envio do resumo | ✅ Testado | E-mails com assunto `Resumo dos avisos da faculdade` chegaram ao meu Gmail pessoal em 08/12/2026 |
| Execução completa de ponta a ponta | ✅ Testado | **4 execuções bem-sucedidas em 08/12/2026** — 13:26:20 (1,164s), 13:31:19 (4,096s), 13:33:02 (1,12s) e 13:35:05 (6,2s, ID #16134, versão `166b0c9d`). Ver [`prints/05-executions.png`](./prints/05-executions.png) |
| Ativação / produção | ✅ **Ativo** | `active: true` no `workflow.json`; selo **Published** no editor (ver prints). O fluxo passa a rodar sozinho todo dia às 7h00 |

**Resumo da validação:** validei o fluxo de ponta a ponta com e-mails reais:
busca, resumo pela IA e entrega por e-mail funcionaram nas 4 execuções de teste
em 08/12/2026, e o workflow foi publicado.

---

## 7. Limitações

1. 🟡 **Um e-mail de resumo por aviso encontrado** — o nó **Send a message** roda
   uma vez por item que chega a ele. Como o AI Agent gera um único resumo
   consolidado de todos os avisos, quando há 2 avisos eu recebo **2 e-mails
   com o mesmo resumo**. Funciona, mas é redundante. Melhoria possível: agregar
   os itens em um só antes do envio (por exemplo, um nó Aggregate ou Code que
   junte tudo em um item único) para enviar sempre um único e-mail por dia.
2. 🟡 **Canvas do workflow em diagrama** — o print direto do canvas não enquadrou
   todos os nós na captura, então o arquivo
   [`prints/01-canvas-workflow.png`](./prints/01-canvas-workflow.png) é um diagrama
   do fluxo que montei a partir do `workflow.json` real (os 5 nós e as conexões,
   incluindo a ligação do Groq Chat Model como *Model* do AI Agent). Os demais
   prints são capturas reais do n8n.
3. 🟡 **Filtro de busca amplo** — o nó do Gmail busca todos os não lidos das
   últimas 24h, sem filtro de remetente/pasta. E-mails pessoais na conta da
   faculdade também entrariam no resumo (o prompt orienta a IA a ignorar o que
   não for aviso, mas um filtro por remetente seria mais robusto).
4. 🟡 **Primeira execução automática ainda não observada** — o fluxo foi publicado
   em 08/12/2026 e as 4 execuções registradas foram manuais (testes). A primeira
   execução automática do gatilho diário (7h00) ainda não aconteceu; vou
   acompanhar a execução da manhã seguinte para confirmar o ciclo completo.

---

## 8. Próximos passos

1. Corrigir o envio duplicado: agregar os itens em um só antes do nó
   **Send a message** para chegar sempre um único e-mail de resumo por dia.
2. Acompanhar a primeira execução automática das 7h00 e confirmar o recebimento
   do resumo.
3. Se possível, substituir o diagrama do canvas por um print direto do editor
   com todos os nós visíveis.
4. Subir os prints desta pasta para o GitHub (a API do GitHub não aceita arquivos
   binários — o upload é manual, pela interface web); nesta entrega, os prints
   vão anexados junto com a documentação.

---

## 9. Prints da automação

| Print | Conteúdo |
|---|---|
| [`01-canvas-workflow.png`](./prints/01-canvas-workflow.png) | Diagrama do workflow (5 nós e conexões), montado a partir do `workflow.json` |
| [`02-ai-agent-prompt.png`](./prints/02-ai-agent-prompt.png) | AI Agent — prompt em Expression com os dados dos e-mails |
| [`03-gmail-send.png`](./prints/03-gmail-send.png) | Gmail — Send a message: destinatário, assunto e corpo `{{ $json.output }}` |
| [`04-settings-timezone.png`](./prints/04-settings-timezone.png) | Settings — fuso `America/Sao Paulo`, workflow `skxpITzPrBQuaVTT` |
| [`05-executions.png`](./prints/05-executions.png) | Aba Executions — 4 execuções bem-sucedidas em 08/12/2026 |
| [`06-groq-chat-model.png`](./prints/06-groq-chat-model.png) | Groq Chat Model — `openai/gpt-oss-120b`, credencial anexada |

> Os prints estão na pasta [`prints/`](./prints/) e vão anexados nesta entrega
> junto com a documentação; no GitHub eles ainda precisam ser enviados
> manualmente (ver seção 8, item 4).

---

## 10. Arquivos desta entrega

```
DESAFIO N8N/
├── README.md            # Visão curta da pasta
├── documentacao.md      # Este arquivo — documentação descritiva do problema e do fluxo
├── workflow.json        # Código completo do fluxo (exportação JSON do n8n, versão 166b0c9d, ativo)
└── prints/
    ├── 01-canvas-workflow.png
    ├── 02-ai-agent-prompt.png
    ├── 03-gmail-send.png
    ├── 04-settings-timezone.png
    ├── 05-executions.png
    └── 06-groq-chat-model.png
```

**Atividade:** Atividade n8n — Desafio Richas (Instituto Caldeira, trilha IA e Dados).
Prazo original: 22/11/2026 às 23:59 (entrega em atraso — nada enviado à plataforma até 08/12/2026).
