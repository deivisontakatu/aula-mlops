# Desafio 2: relatório

**Aluno(a):**
**Aluno(a):** Deivison Takatu

## 1. Execução do pipeline

Cole o endereço da execução verde na aba **Actions** (a do commit do endpoint):

**Link:** https://github.com/deivisontakatu/aula-mlops/actions/runs/47453742684

| Job | Duração |
|---|---|
| `testes` | 1m 8s |
| `imagem` | 1m 57s |

## 2. Imagem publicada

Em **Packages**, abra a imagem e copie o nome e a tag do commit (7 caracteres):

**Imagem:** `ghcr.io/deivisontakatu/aula-mlops:fd6ab60`

## 3. O endpoint na imagem publicada

Cole a resposta do `curl` do passo 4:

```json

{
  "cnt": [55, 29, 17, 13, 11, 41, 173, 486, 707, 340, 206, 228, 296, 271, 253, 278, 451, 871, 851, 607, 447, 328, 251, 163],
  "total": 7373,
  "model_version": "1"
}
```

## 4. Complete a tabela

| | Valor |
|---|---|
| Total previsto para 15/08/2012 | |
| Hora com mais aluguéis previstos | |
| `model_version` | |
| | |
|---|---:|
| Total previsto para 15/08/2012 | 7.373 aluguéis |
| Hora com mais aluguéis previstos | 17h, com 871 aluguéis |
| `model_version` | `1` |
