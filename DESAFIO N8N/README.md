# Desafio n8n — Resumo avisos e-mail da faculdade

Automação no n8n que resume todo dia, às 7h00, os avisos da faculdade recebidos
por e-mail (IFRS), usando IA (Groq `openai/gpt-oss-120b`), e envia o resumo por
e-mail para o Gmail pessoal.

**Atividade:** Atividade n8n — Desafio Richas (Instituto Caldeira, trilha IA e Dados)

## Arquivos

- [`documentacao.md`](./documentacao.md) — documentação descritiva completa
  (problema, fluxo nó por nó, validação, limitações e próximos passos)
- [`workflow.json`](./workflow.json) — código completo do fluxo (exportação JSON do n8n)
- [`prints/`](./prints/) — prints da automação (canvas, cada nó, execuções e settings)

> ✅ **Status em 08/12/2026:** fluxo **completo, testado e publicado** (ativo).
> Credencial do Gmail da faculdade conectada, fuso `America/Sao_Paulo`, nó de
> envio funcionando e **4 execuções bem-sucedidas em 08/12/2026**, com o resumo
> entregue por e-mail. Limitação conhecida: um e-mail de resumo por aviso
> encontrado (ver seção 7 de `documentacao.md`).
