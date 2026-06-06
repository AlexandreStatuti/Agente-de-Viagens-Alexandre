"""
🛫 Agente de Busca de Voos Baratos
CLI para encontrar as melhores ofertas de passagens aéreas.

Uso:
    python main.py buscar --origem GRU --destino GIG --data-ida 2026-07-15
    python main.py buscar --origem GRU --destino GIG --data-ida 2026-07-15 --flexivel
    python main.py buscar --origem GRU --destino GIG --data-ida 2026-07-15 --data-volta 2026-07-20
    python main.py buscar --origem GRU --destino GIG --data-ida 2026-07-15 --abrir-navegador
    python main.py aeroportos
"""

import sys
from datetime import date, datetime
from typing import Optional

import typer
from rich.console import Console
from rich.prompt import Prompt, Confirm

from models import SearchQuery, CabinClass
from providers.mock_provider import MockFlightProvider
from search_engine import SearchEngine
from display import (
    exibir_banner,
    exibir_resultados,
    exibir_detalhes_voo,
    exibir_aeroportos,
    criar_spinner,
    console as display_console,
)
from browser import abrir_google_flights
from config import EMOJIS

# ═══════════════════════════════════════════════════════════════
# App CLI
# ═══════════════════════════════════════════════════════════════

app = typer.Typer(
    name="voos-baratos",
    help=f"{EMOJIS['aviao']} Agente de Busca de Voos Baratos — Encontre as melhores ofertas!",
    add_completion=False,
    rich_markup_mode="rich",
)

console = Console()


def _validar_data(data_str: str) -> date:
    """Valida e converte string de data para objeto date."""
    try:
        data = datetime.strptime(data_str, "%Y-%m-%d").date()
    except ValueError:
        console.print(f"[bold red]  ✗ Data inválida: {data_str}[/bold red]")
        console.print(f"  [dim]Use o formato AAAA-MM-DD (ex: 2026-07-15)[/dim]")
        raise typer.Exit(1)
    
    if data < date.today():
        console.print(f"[bold red]  ✗ A data {data_str} já passou![/bold red]")
        raise typer.Exit(1)
    
    return data


def _validar_aeroporto(codigo: str) -> str:
    """Valida código de aeroporto."""
    codigo = codigo.upper().strip()
    if len(codigo) != 3 or not codigo.isalpha():
        console.print(f"[bold red]  ✗ Código IATA inválido: {codigo}[/bold red]")
        console.print(f"  [dim]Use um código de 3 letras (ex: GRU, GIG, BSB)[/dim]")
        console.print(f"  [dim]Execute 'python main.py aeroportos' para ver a lista.[/dim]")
        raise typer.Exit(1)
    return codigo


# ═══════════════════════════════════════════════════════════════
# Comando: buscar
# ═══════════════════════════════════════════════════════════════

@app.command()
def buscar(
    origem: str = typer.Option(
        ..., "--origem", "-o",
        help="Código IATA do aeroporto de origem (ex: GRU)",
    ),
    destino: str = typer.Option(
        ..., "--destino", "-d",
        help="Código IATA do aeroporto de destino (ex: GIG)",
    ),
    data_ida: str = typer.Option(
        ..., "--data-ida", "-i",
        help="Data de ida no formato AAAA-MM-DD",
    ),
    data_volta: Optional[str] = typer.Option(
        None, "--data-volta", "-v",
        help="Data de volta no formato AAAA-MM-DD (opcional, omita para só ida)",
    ),
    flexivel: bool = typer.Option(
        False, "--flexivel", "-f",
        help="Buscar datas flexíveis (±3 dias ao redor da data de ida)",
    ),
    passageiros: int = typer.Option(
        1, "--passageiros", "-p",
        help="Número de passageiros (1-9)",
        min=1, max=9,
    ),
    max_resultados: int = typer.Option(
        10, "--max", "-m",
        help="Máximo de resultados a exibir",
        min=1, max=50,
    ),
    abrir_navegador: bool = typer.Option(
        False, "--abrir-navegador", "-b",
        help="Abrir Google Flights no navegador após a busca",
    ),
    detalhes: bool = typer.Option(
        False, "--detalhes",
        help="Exibir detalhes completos dos 3 voos mais baratos",
    ),
):
    """
    🔍 Buscar voos baratos entre dois aeroportos.
    
    Exemplos:
        python main.py buscar -o GRU -d GIG -i 2026-07-15
        python main.py buscar -o GRU -d SSA -i 2026-07-15 -f
        python main.py buscar -o GRU -d GIG -i 2026-07-15 -v 2026-07-20 -b
    """
    exibir_banner()

    # Validações
    origem = _validar_aeroporto(origem)
    destino = _validar_aeroporto(destino)
    
    if origem == destino:
        console.print(f"[bold red]  ✗ Origem e destino não podem ser iguais![/bold red]")
        raise typer.Exit(1)

    dt_ida = _validar_data(data_ida)
    dt_volta = _validar_data(data_volta) if data_volta else None

    if dt_volta and dt_volta <= dt_ida:
        console.print(f"[bold red]  ✗ A data de volta deve ser após a data de ida![/bold red]")
        raise typer.Exit(1)

    # Montar query
    query = SearchQuery(
        origem=origem,
        destino=destino,
        data_ida=dt_ida,
        data_volta=dt_volta,
        passageiros=passageiros,
        flexivel=flexivel,
        max_resultados=max_resultados,
    )

    # Buscar
    provider = MockFlightProvider()
    engine = SearchEngine(provider)

    tipo_busca = "Buscando em datas flexíveis..." if flexivel else "Buscando voos..."
    with criar_spinner(tipo_busca):
        resultado = engine.buscar(query)

    # Exibir resultados
    exibir_resultados(resultado)

    # Detalhes dos top 3
    if detalhes and resultado.voos:
        console.print()
        console.print(
            f"  {EMOJIS['lupa']} [bold]Detalhes dos Voos Mais Baratos:[/bold]"
        )
        console.print()
        for idx, voo in enumerate(resultado.voos[:3], 1):
            exibir_detalhes_voo(voo, idx)
            console.print()

    # Abrir navegador
    if abrir_navegador:
        abrir_google_flights(
            origem=query.origem,
            destino=query.destino,
            data_ida=query.data_ida,
            data_volta=query.data_volta,
            passageiros=query.passageiros,
        )


# ═══════════════════════════════════════════════════════════════
# Comando: interativo
# ═══════════════════════════════════════════════════════════════

@app.command()
def interativo():
    """
    🎮 Modo interativo — o bot pergunta as informações passo a passo.
    """
    exibir_banner()

    console.print(
        f"  {EMOJIS['foguete']} [bold bright_cyan]Modo Interativo[/bold bright_cyan]"
    )
    console.print(f"  [dim]Responda as perguntas abaixo para buscar voos.[/dim]")
    console.print()

    # Origem
    origem = Prompt.ask(
        f"  {EMOJIS['aviao']} Aeroporto de [bold]origem[/bold] (código IATA)",
        default="GRU",
    )
    origem = _validar_aeroporto(origem)

    # Destino
    destino = Prompt.ask(
        f"  {EMOJIS['aviao']} Aeroporto de [bold]destino[/bold] (código IATA)",
    )
    destino = _validar_aeroporto(destino)

    if origem == destino:
        console.print(f"[bold red]  ✗ Origem e destino não podem ser iguais![/bold red]")
        raise typer.Exit(1)

    # Data ida
    data_ida_str = Prompt.ask(
        f"  {EMOJIS['calendario']} Data de [bold]ida[/bold] (AAAA-MM-DD)",
    )
    dt_ida = _validar_data(data_ida_str)

    # Data volta
    ida_volta = Confirm.ask(
        f"  {EMOJIS['calendario']} Incluir [bold]volta[/bold]?",
        default=False,
    )
    dt_volta = None
    if ida_volta:
        data_volta_str = Prompt.ask(
            f"  {EMOJIS['calendario']} Data de [bold]volta[/bold] (AAAA-MM-DD)",
        )
        dt_volta = _validar_data(data_volta_str)
        if dt_volta <= dt_ida:
            console.print(f"[bold red]  ✗ A data de volta deve ser após a ida![/bold red]")
            raise typer.Exit(1)

    # Passageiros
    passageiros_str = Prompt.ask(
        f"  👥 Número de [bold]passageiros[/bold]",
        default="1",
    )
    try:
        passageiros = int(passageiros_str)
        if not 1 <= passageiros <= 9:
            raise ValueError
    except ValueError:
        console.print(f"[bold red]  ✗ Número inválido (1-9)[/bold red]")
        raise typer.Exit(1)

    # Flexível
    flexivel = Confirm.ask(
        f"  {EMOJIS['lupa']} Buscar [bold]datas flexíveis[/bold] (±3 dias)?",
        default=False,
    )

    console.print()

    # Montar query e buscar
    query = SearchQuery(
        origem=origem,
        destino=destino,
        data_ida=dt_ida,
        data_volta=dt_volta,
        passageiros=passageiros,
        flexivel=flexivel,
    )

    provider = MockFlightProvider()
    engine = SearchEngine(provider)

    tipo_busca = "Buscando em datas flexíveis..." if flexivel else "Buscando voos..."
    with criar_spinner(tipo_busca):
        resultado = engine.buscar(query)

    exibir_resultados(resultado)

    # Perguntar se quer abrir no navegador
    console.print()
    abrir = Confirm.ask(
        f"  {EMOJIS['globo']} Abrir [bold]Google Flights[/bold] no navegador?",
        default=False,
    )
    if abrir:
        abrir_google_flights(
            origem=query.origem,
            destino=query.destino,
            data_ida=query.data_ida,
            data_volta=query.data_volta,
            passageiros=query.passageiros,
        )


# ═══════════════════════════════════════════════════════════════
# Comando: aeroportos
# ═══════════════════════════════════════════════════════════════

@app.command()
def aeroportos():
    """
    🌍 Listar todos os aeroportos disponíveis com códigos IATA.
    """
    exibir_banner()
    exibir_aeroportos()


# ═══════════════════════════════════════════════════════════════
# Entry point
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app()
