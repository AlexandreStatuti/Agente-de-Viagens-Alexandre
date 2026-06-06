"""
Configurações e constantes do Agente de Busca de Voos Baratos.
"""

from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# Diretórios
# ═══════════════════════════════════════════════════════════════
BASE_DIR = Path(__file__).parent
AIRPORTS_FILE = BASE_DIR / "airports.json"

# ═══════════════════════════════════════════════════════════════
# Busca
# ═══════════════════════════════════════════════════════════════
MAX_RESULTADOS_PADRAO = 10
DIAS_FLEXIBILIDADE = 3
MOEDA_PADRAO = "BRL"

# ═══════════════════════════════════════════════════════════════
# Provedor padrão
# ═══════════════════════════════════════════════════════════════
# Opções: "mock", "amadeus", "serpapi"
PROVEDOR_PADRAO = "mock"

# ═══════════════════════════════════════════════════════════════
# Google Flights URL base
# ═══════════════════════════════════════════════════════════════
GOOGLE_FLIGHTS_URL = "https://www.google.com/travel/flights"

# ═══════════════════════════════════════════════════════════════
# Companhias Aéreas Brasileiras
# ═══════════════════════════════════════════════════════════════
COMPANHIAS = {
    "LATAM": {"codigo": "LA", "cor": "#1B0088"},
    "GOL": {"codigo": "G3", "cor": "#FF6600"},
    "Azul": {"codigo": "AD", "cor": "#2168AA"},
    "VOEPASS": {"codigo": "2Z", "cor": "#003366"},
    "ITA": {"codigo": "3O", "cor": "#FF0000"},
}

# ═══════════════════════════════════════════════════════════════
# Tema Visual (Rich)
# ═══════════════════════════════════════════════════════════════
TEMA = {
    "titulo": "bold bright_cyan",
    "subtitulo": "dim cyan",
    "preco_barato": "bold bright_green",
    "preco_medio": "bold yellow",
    "preco_caro": "bold red",
    "direto": "bright_green",
    "uma_parada": "yellow",
    "varias_paradas": "red",
    "destaque": "bold bright_magenta",
    "info": "dim white",
    "borda": "bright_blue",
    "companhia": "bold bright_cyan",
    "horario": "bright_white",
    "duracao": "dim bright_yellow",
    "separador": "dim blue",
}

# ═══════════════════════════════════════════════════════════════
# Cores da GUI (Tkinter)
# ═══════════════════════════════════════════════════════════════
GUI_CORES = {
    "fundo": "#121824",            # Dark Navy
    "fundo_card": "#1e293b",       # Slate 800
    "texto": "#f8fafc",            # Slate 50
    "texto_secundario": "#94a3b8",    # Slate 400
    "primaria": "#3b82f6",         # Blue 500
    "primaria_hover": "#2563eb",   # Blue 600
    "sucesso": "#10b981",          # Emerald 500
    "sucesso_hover": "#059669",     # Emerald 600
    "alerta": "#f59e0b",           # Amber 500
    "erro": "#ef4444",             # Red 500
    "borda": "#334155",            # Slate 700
}

# ═══════════════════════════════════════════════════════════════
# Emojis
# ═══════════════════════════════════════════════════════════════
EMOJIS = {
    "aviao": "✈️",
    "dinheiro": "💰",
    "calendario": "📅",
    "relogio": "⏱️",
    "estrela": "⭐",
    "foguete": "🚀",
    "lupa": "🔍",
    "check": "✅",
    "alerta": "⚠️",
    "globo": "🌍",
    "seta": "➜",
    "barato": "🟢",
    "medio": "🟡",
    "caro": "🔴",
    "trofeu": "🏆",
    "grafico": "📊",
}
