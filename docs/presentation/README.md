# Apresentação

Material gerado para a apresentação de 10 minutos: as tabelas dos slides de resultado e as animações dos movimentos.
Usa as mesmas tabelas de `data/outputs/`.

| Arquivo | O que é |
|---|---|
| [results.md](results.md) | tabelas dos slides de resultado (gerado) |
| `scripts/` | os dois geradores abaixo (tabelas e animações) |
| `figures/*.gif` | animações (gerado); `*_inicio.png` e `*.png` são o primeiro e o último quadro |
| `figures/steps/` | as animações cortadas em etapas para o deck do Claude Slides (gerado), em versão compacta (sem título nem painel, letras maiores): `<nome>_<k>.mp4` toca uma vez e para no último quadro (não versionado: gere de novo), `<nome>_<k>.png` é a capa (etapa sem movimento sai só em PNG), `<nome>.json` tem o texto de cada etapa para o slide; `instancia.png` é a figura do slide do problema |

## Gerar de novo

```powershell
uv run python docs/presentation/scripts/make_presentation_tables.py
```

```powershell
uv run --with imageio --with imageio-ffmpeg python docs/presentation/scripts/make_presentation_gifs.py
```

O primeiro lê `data/outputs/tables/summary.csv` e `docs/experiments/path_relinking_mh_vs_pr.md`. O segundo roda o código de
`src/` numa instância de brinquedo (4 facilidades, 6 clientes) e confere cada quadro: viabilidade, custo pela
`avaliacao`, decodificador e busca local iguais aos do código.
