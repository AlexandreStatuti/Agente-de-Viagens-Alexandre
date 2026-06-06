"""
Módulo para abrir o Google Flights no navegador.
Usa webbrowser (stdlib) para abrir a URL pré-configurada.
"""

import webbrowser
from datetime import date
from typing import Optional
from urllib.parse import urlencode

from rich.console import Console

from config import GOOGLE_FLIGHTS_URL, EMOJIS

console = Console()


def construir_url_google_flights(
    origem: str,
    destino: str,
    data_ida: date,
    data_volta: Optional[date] = None,
    passageiros: int = 1,
) -> str:
    """
    Constrói URL do Google Flights com os parâmetros da busca.
    
    Nota: O Google Flights usa URLs dinâmicas codificadas, então usamos
    a URL de busca genérica que redireciona para a interface correta.
    """
    # Formato: /travel/flights?q=flights+from+GRU+to+GIG+on+2026-07-15
    partes = [f"flights from {origem} to {destino}"]
    partes.append(f"on {data_ida.strftime('%Y-%m-%d')}")
    
    if data_volta:
        partes.append(f"return {data_volta.strftime('%Y-%m-%d')}")

    query_str = " ".join(partes)
    
    params = {
        "q": query_str,
        "curr": "BRL",
        "hl": "pt-BR",
    }
    
    return f"{GOOGLE_FLIGHTS_URL}?{urlencode(params)}"


def abrir_google_flights(
    origem: str,
    destino: str,
    data_ida: date,
    data_volta: Optional[date] = None,
    passageiros: int = 1,
) -> None:
    """
    Abre o Google Flights no navegador padrão com a busca pré-configurada.
    """
    url = construir_url_google_flights(origem, destino, data_ida, data_volta, passageiros)
    
    console.print()
    console.print(
        f"  {EMOJIS['globo']} Abrindo Google Flights no navegador...",
        style="bold bright_cyan"
    )
    console.print(f"  [dim]{url}[/dim]")
    console.print()
    
    webbrowser.open(url)
