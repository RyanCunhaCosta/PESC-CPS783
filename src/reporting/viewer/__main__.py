"""``python -m src.reporting.viewer``: gera a página e a abre no navegador."""

import webbrowser

from src.reporting.viewer.build import gerar

if __name__ == "__main__":
    caminho = gerar()
    print(f"Gravado em {caminho}")
    webbrowser.open(caminho.as_uri())
