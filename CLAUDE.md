# CLAUDE.md — ai-contrib

Hook Claude Code que stampa PRs automaticamente com um bloco de AI Contribution.

## O que este projeto faz

Quando um PR é aberto (via `gh pr create` ou MCP `create_pull_request`), o hook:
1. Coleta contexto git da branch atual
2. Cria um GitHub Gist com o metadata da sessão
3. Injeta o bloco AI Contribution no body do PR

## Arquitetura

```
hooks/post_tool_use.py   # Hook PostToolUse — detecta abertura de PR
scripts/stamp_pr.py      # Lógica principal: gist + bloco + injeção no PR
scripts/install.py       # Instala/desinstala o hook em ~/.claude/settings.json
```

## Regras do projeto

- Sem dependências externas além de stdlib Python e `gh` CLI
- O hook deve ser rápido e silencioso — nunca bloquear o fluxo do Claude
- Falhas no hook não devem interromper o trabalho (sempre `check=False` em subprocessos críticos)
- `stamp_pr.py` é o único ponto que faz I/O externo (gh CLI)

## Como testar localmente

```bash
# Simular entrada do hook com um PR criado via gh
echo '{"tool_name":"Bash","tool_input":{"command":"gh pr create"},"tool_response":{"output":"https://github.com/NatanRigailo/test-repo/pull/1"}}' \
  | python3 hooks/post_tool_use.py
```

## Variáveis de ambiente

- `CLAUDE_MODEL` — identificador do modelo exibido no bloco (ex: `Claude Code (claude-sonnet-4-6)`)
