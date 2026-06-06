"""
Módulo de exibição visual com Rich.
Renderiza resultados de busca de voos com tabelas, cards e calendário de preços.
"""

import json
from datetime import date
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.columns import Columns
from rich.layout import Layout
from rich import box
from rich.align import Align
from rich.rule import Rule
from rich.padding import Padding

from models import Flight, SearchQuery, SearchResult, DatePrice
from config import TEMA, EMOJIS, AIRPORTS_FILE


console = Console()


def _carregar_aeroportos() -> dict:
    """Carrega base de aeroportos do JSON."""
    try:
        with open(AIRPORTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _nome_aeroporto(codigo: str) -> str:
    """Retorna nome da cidade do aeroporto pelo código IATA."""
    aeroportos = _carregar_aeroportos()
    info = aeroportos.get(codigo.upper(), {})
    return info.get("cidade", codigo)


def _classificar_preco(preco: float, preco_min: float, preco_max: float) -> str:
    """Classifica preço como barato/médio/caro baseado no range."""
    if preco_max == preco_min:
        return "barato"
    percentil = (preco - preco_min) / (preco_max - preco_min)
    if percentil <= 0.33:
        return "barato"
    elif percentil <= 0.66:
        return "medio"
    return "caro"


def _style_preco(classificacao: str) -> str:
    """Retorna o estilo Rich baseado na classificação de preço."""
    estilos = {
        "barato": TEMA["preco_barato"],
        "medio": TEMA["preco_medio"],
        "caro": TEMA["preco_caro"],
    }
    return estilos.get(classificacao, TEMA["preco_medio"])


def _style_paradas(paradas: int) -> str:
    """Retorna o estilo Rich para o número de paradas."""
    if paradas == 0:
        return TEMA["direto"]
    elif paradas == 1:
        return TEMA["uma_parada"]
    return TEMA["varias_paradas"]


def _emoji_preco(classificacao: str) -> str:
    """Retorna emoji baseado na classificação."""
    emojis = {
        "barato": EMOJIS["barato"],
        "medio": EMOJIS["medio"],
        "caro": EMOJIS["caro"],
    }
    return emojis.get(classificacao, "")


# ═══════════════════════════════════════════════════════════════
# Banner e cabeçalho
# ═══════════════════════════════════════════════════════════════

def exibir_banner():
    """Exibe o banner de boas-vindas do aplicativo."""
    banner = """
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║     ✈️   𝗔𝗚𝗘𝗡𝗧𝗘  𝗕𝗨𝗦𝗖𝗔  𝗩𝗢𝗢𝗦  𝗕𝗔𝗥𝗔𝗧𝗢𝗦   ✈️                ║
║                                                                  ║
║     Encontre as melhores ofertas de passagens aéreas             ║
║     com busca inteligente e datas flexíveis                      ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝"""
    console.print(banner, style="bold bright_cyan")
    console.print()


def exibir_cabecalho_busca(query: SearchQuery):
    """Exibe o cabeçalho com os parâmetros da busca."""
    cidade_orig = _nome_aeroporto(query.origem)
    cidade_dest = _nome_aeroporto(query.destino)

    # Linha da rota
    rota = Text()
    rota.append(f"  {EMOJIS['aviao']}  ", style="bold")
    rota.append(f"{cidade_orig} ", style=TEMA["companhia"])
    rota.append(f"({query.origem})", style=TEMA["info"])
    rota.append(f"  {EMOJIS['seta']}  ", style=TEMA["destaque"])
    rota.append(f"{cidade_dest} ", style=TEMA["companhia"])
    rota.append(f"({query.destino})", style=TEMA["info"])

    # Detalhes
    detalhes = Text()
    detalhes.append(f"  {EMOJIS['calendario']}  ", style="bold")
    detalhes.append(f"{query.data_ida.strftime('%d/%m/%Y')}", style=TEMA["horario"])
    
    if query.data_volta:
        detalhes.append(f"  ↔  ", style=TEMA["separador"])
        detalhes.append(f"{query.data_volta.strftime('%d/%m/%Y')}", style=TEMA["horario"])
    
    detalhes.append(f"   │   ", style=TEMA["separador"])
    detalhes.append(f"{query.tipo_viagem_label}", style=TEMA["info"])
    detalhes.append(f"   │   ", style=TEMA["separador"])
    detalhes.append(f"{query.passageiros} passageiro(s)", style=TEMA["info"])
    
    if query.flexivel:
        detalhes.append(f"   │   ", style=TEMA["separador"])
        detalhes.append(f"{EMOJIS['lupa']} Datas Flexíveis", style=TEMA["destaque"])

    painel = Panel(
        Padding(Text.assemble(rota, "\n", detalhes), (1, 2)),
        title=f"{EMOJIS['lupa']} Busca de Voos",
        title_align="left",
        border_style=TEMA["borda"],
        box=box.DOUBLE,
    )
    console.print(painel)
    console.print()


# ═══════════════════════════════════════════════════════════════
# Tabela principal de resultados
# ═══════════════════════════════════════════════════════════════

def exibir_resultados(resultado: SearchResult):
    """Exibe os resultados da busca de voos."""
    exibir_cabecalho_busca(resultado.query)

    if not resultado.voos:
        console.print(
            Panel(
                f"  {EMOJIS['alerta']}  Nenhum voo encontrado para esta rota e data.",
                style="bold yellow",
                box=box.ROUNDED,
            )
        )
        return

    # Se busca flexível, mostrar calendário de preços primeiro
    if resultado.query.flexivel and resultado.precos_por_data:
        exibir_calendario_precos(resultado.precos_por_data, resultado.query.data_ida)

    # Tabela principal de voos
    exibir_tabela_voos(resultado.voos, resultado.query)

    # Rodapé
    exibir_rodape(resultado)


def exibir_tabela_voos(voos: list[Flight], query: SearchQuery):
    """Exibe tabela com os voos encontrados."""
    if not voos:
        return

    precos = [v.preco for v in voos]
    preco_min = min(precos)
    preco_max = max(precos)

    table = Table(
        title=f"{EMOJIS['aviao']}  Top {len(voos)} Voos Mais Baratos",
        box=box.HEAVY_HEAD,
        show_lines=True,
        title_style=TEMA["titulo"],
        border_style=TEMA["separador"],
        header_style="bold bright_white on dark_blue",
        pad_edge=True,
        padding=(0, 1),
    )

    table.add_column("#", style="dim", width=3, justify="center")
    table.add_column("Companhia", style=TEMA["companhia"], min_width=10)
    table.add_column("Voo", style="dim white", width=8)
    table.add_column("Partida", style=TEMA["horario"], width=7, justify="center")
    table.add_column("Chegada", style=TEMA["horario"], width=7, justify="center")
    table.add_column("Duração", style=TEMA["duracao"], width=8, justify="center")
    table.add_column("Paradas", width=14, justify="center")
    table.add_column("Preço", justify="right", min_width=14)

    for idx, voo in enumerate(voos, 1):
        classificacao = _classificar_preco(voo.preco, preco_min, preco_max)
        emoji = _emoji_preco(classificacao)
        style_preco = _style_preco(classificacao)
        
        # Paradas formatadas
        if voo.paradas == 0:
            paradas_str = f"[{_style_paradas(0)}]✓ Direto[/{_style_paradas(0)}]"
        elif voo.paradas == 1:
            paradas_str = f"[{_style_paradas(1)}]● 1 parada[/{_style_paradas(1)}]"
        else:
            paradas_str = f"[{_style_paradas(2)}]● {voo.paradas} paradas[/{_style_paradas(2)}]"

        # Preço formatado
        preco_str = f"[{style_preco}]{emoji} {voo.preco_formatado}[/{style_preco}]"

        # Destacar o mais barato
        row_style = ""
        rank = str(idx)
        if idx == 1:
            rank = f"[bold bright_green]{EMOJIS['trofeu']}[/bold bright_green]"

        table.add_row(
            rank,
            voo.companhia_principal,
            voo.numero_voo_principal,
            voo.horario_partida.strftime("%H:%M"),
            voo.horario_chegada.strftime("%H:%M"),
            voo.duracao_total_formatada,
            paradas_str,
            preco_str,
            style=row_style,
        )

    console.print(table)
    console.print()


# ═══════════════════════════════════════════════════════════════
# Calendário de preços (busca flexível)
# ═══════════════════════════════════════════════════════════════

def exibir_calendario_precos(precos_por_data: list[DatePrice], data_original: date):
    """Exibe calendário visual de preços por data."""
    if not precos_por_data:
        return

    precos = [dp.preco_minimo for dp in precos_por_data]
    preco_min = min(precos)
    preco_max = max(precos)

    console.print(
        Rule(
            f" {EMOJIS['calendario']} Calendário de Preços — Datas Flexíveis ",
            style=TEMA["borda"],
        )
    )
    console.print()

    # Criar cards para cada data
    cards = []
    for dp in precos_por_data:
        classificacao = _classificar_preco(dp.preco_minimo, preco_min, preco_max)
        emoji = _emoji_preco(classificacao)
        style = _style_preco(classificacao)
        
        # Nome do dia da semana em português
        dias_semana = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
        dia_nome = dias_semana[dp.data.weekday()]

        # Marcar a data original
        marcador = " ◄" if dp.data == data_original else ""
        borda_style = "bold bright_yellow" if dp.data == data_original else TEMA["separador"]
        
        # Card do dia
        titulo = f"{dia_nome} {dp.data.strftime('%d/%m')}{marcador}"
        
        conteudo = Text()
        conteudo.append(f"\n  {emoji} ", style="bold")
        conteudo.append(f"R$ {dp.preco_minimo:,.0f}", style=style)
        conteudo.append(f"\n  {dp.quantidade_voos} voos", style="dim")
        conteudo.append("\n")

        # Adicionar barra visual de preço
        if preco_max > preco_min:
            ratio = 1 - (dp.preco_minimo - preco_min) / (preco_max - preco_min)
            bar_len = max(1, int(ratio * 10))
            bar_char = "█" * bar_len + "░" * (10 - bar_len)
        else:
            bar_char = "█" * 10
        
        conteudo.append(f"  {bar_char}", style=style)
        conteudo.append("\n")

        card = Panel(
            conteudo,
            title=titulo,
            title_align="center",
            border_style=borda_style,
            box=box.ROUNDED,
            width=20,
        )
        cards.append(card)

    console.print(Columns(cards, equal=True, expand=True))
    console.print()

    # Resumo
    data_melhor = min(precos_por_data, key=lambda dp: dp.preco_minimo)
    data_pior = max(precos_por_data, key=lambda dp: dp.preco_minimo)
    economia = data_pior.preco_minimo - data_melhor.preco_minimo

    resumo = Text()
    resumo.append(f"  {EMOJIS['trofeu']} Melhor data: ", style="bold")
    resumo.append(
        f"{data_melhor.data.strftime('%d/%m/%Y')} ",
        style=TEMA["preco_barato"],
    )
    resumo.append(f"(R$ {data_melhor.preco_minimo:,.2f})", style=TEMA["preco_barato"])
    
    if economia > 0:
        resumo.append(f"  │  ", style=TEMA["separador"])
        resumo.append(f"{EMOJIS['dinheiro']} Economia de até ", style="bold")
        resumo.append(f"R$ {economia:,.2f}", style=TEMA["preco_barato"])
        resumo.append(" comparado ao dia mais caro", style="dim")

    console.print(
        Panel(resumo, border_style=TEMA["borda"], box=box.ROUNDED)
    )
    console.print()


# ═══════════════════════════════════════════════════════════════
# Detalhes de um voo (card expandido)
# ═══════════════════════════════════════════════════════════════

def exibir_detalhes_voo(voo: Flight, posicao: int = 1):
    """Exibe detalhes completos de um voo em formato de card."""
    conteudo = Text()
    
    for idx, trecho in enumerate(voo.trechos):
        if idx > 0:
            conteudo.append(f"\n  ⋯ Conexão ({trecho.aeroporto_origem})", style="dim yellow")
            conteudo.append("\n\n")

        cidade_orig = _nome_aeroporto(trecho.aeroporto_origem)
        cidade_dest = _nome_aeroporto(trecho.aeroporto_destino)

        conteudo.append(f"  {trecho.companhia}", style=TEMA["companhia"])
        conteudo.append(f"  {trecho.numero_voo}", style="dim")
        conteudo.append("\n")
        conteudo.append(f"  {trecho.horario_partida.strftime('%H:%M')}", style=TEMA["horario"])
        conteudo.append(f"  {cidade_orig} ({trecho.aeroporto_origem})", style="white")
        conteudo.append("\n")
        conteudo.append(f"    │  {trecho.duracao_formatada}", style=TEMA["duracao"])
        conteudo.append("\n")
        conteudo.append(f"  {trecho.horario_chegada.strftime('%H:%M')}", style=TEMA["horario"])
        conteudo.append(f"  {cidade_dest} ({trecho.aeroporto_destino})", style="white")
        conteudo.append("\n")

    # Preço
    conteudo.append(f"\n  {'─' * 40}", style="dim")
    conteudo.append(f"\n  {EMOJIS['dinheiro']} Total: ", style="bold")
    conteudo.append(f"{voo.preco_formatado}", style=TEMA["preco_barato"])
    conteudo.append("\n")

    titulo = f"{EMOJIS['aviao']} Voo #{posicao} — {voo.companhia_principal}"
    painel = Panel(
        conteudo,
        title=titulo,
        title_align="left",
        border_style=TEMA["borda"],
        box=box.DOUBLE,
    )
    console.print(painel)


# ═══════════════════════════════════════════════════════════════
# Rodapé
# ═══════════════════════════════════════════════════════════════

def exibir_rodape(resultado: SearchResult):
    """Exibe rodapé com estatísticas da busca."""
    texto = Text()
    texto.append(f"  {EMOJIS['grafico']} ", style="bold")
    texto.append(f"{resultado.total_encontrados} voo(s) encontrado(s)", style="dim white")
    texto.append(f"  │  ", style=TEMA["separador"])
    texto.append(f"{EMOJIS['relogio']} ", style="bold")
    texto.append(f"Busca em {resultado.tempo_busca_segundos}s", style="dim white")
    texto.append(f"  │  ", style=TEMA["separador"])
    texto.append(f"Fonte: {resultado.voos[0].provedor if resultado.voos else 'N/A'}", style="dim")

    console.print(
        Panel(texto, border_style="dim", box=box.SIMPLE)
    )


# ═══════════════════════════════════════════════════════════════
# Loading / Spinner
# ═══════════════════════════════════════════════════════════════

def criar_spinner(mensagem: str = "Buscando voos..."):
    """Retorna um contexto de spinner para exibir durante a busca."""
    return console.status(
        f"  {EMOJIS['foguete']} {mensagem}",
        spinner="dots",
        spinner_style=TEMA["destaque"],
    )


# ═══════════════════════════════════════════════════════════════
# Exibir aeroportos disponíveis
# ═══════════════════════════════════════════════════════════════

def exibir_aeroportos():
    """Exibe tabela com todos os aeroportos disponíveis."""
    aeroportos = _carregar_aeroportos()
    
    if not aeroportos:
        console.print("[yellow]Base de aeroportos não encontrada.[/yellow]")
        return

    table = Table(
        title=f"{EMOJIS['globo']} Aeroportos Disponíveis",
        box=box.ROUNDED,
        show_lines=False,
        title_style=TEMA["titulo"],
        border_style=TEMA["separador"],
        header_style="bold bright_white on dark_blue",
    )

    table.add_column("IATA", style="bold bright_cyan", width=6, justify="center")
    table.add_column("Cidade", style="white", min_width=20)
    table.add_column("Estado", style="dim", width=5, justify="center")
    table.add_column("Nome", style="dim white")

    for codigo, info in sorted(aeroportos.items()):
        table.add_row(
            codigo,
            info["cidade"],
            info["estado"],
            info["nome"],
        )

    console.print(table)
