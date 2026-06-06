# ✈️ Agente de Busca de Voos Baratos

Bot Python que busca voos e entrega as opções mais baratas, com interface bonita no terminal e suporte a datas flexíveis.

---

## 🚀 Instalação

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Pronto! Execute o bot
python main.py --help
```

---

## 📖 Como Usar

### Busca Simples
```bash
python main.py buscar --origem GRU --destino GIG --data-ida 2026-07-15
```

### Busca com Datas Flexíveis (±3 dias)
```bash
python main.py buscar -o GRU -d GIG -i 2026-07-15 --flexivel
```

### Busca Ida e Volta
```bash
python main.py buscar -o GRU -d SSA -i 2026-07-15 -v 2026-07-20
```

### Abrir no Google Flights
```bash
python main.py buscar -o GRU -d GIG -i 2026-07-15 --abrir-navegador
```

### Ver Detalhes dos Voos Mais Baratos
```bash
python main.py buscar -o GRU -d GIG -i 2026-07-15 --detalhes
```

### Modo Interativo (Guiado)
```bash
python main.py interativo
```

### Listar Aeroportos
```bash
python main.py aeroportos
```

---

## 🎛️ Opções

| Flag | Atalho | Descrição |
|---|---|---|
| `--origem` | `-o` | Código IATA do aeroporto de origem |
| `--destino` | `-d` | Código IATA do aeroporto de destino |
| `--data-ida` | `-i` | Data de ida (AAAA-MM-DD) |
| `--data-volta` | `-v` | Data de volta (opcional) |
| `--flexivel` | `-f` | Buscar ±3 dias ao redor da data |
| `--passageiros` | `-p` | Número de passageiros (1-9) |
| `--max` | `-m` | Máximo de resultados (padrão: 10) |
| `--abrir-navegador` | `-b` | Abrir Google Flights após busca |
| `--detalhes` | | Mostrar detalhes dos top 3 voos |

---

## 📊 Funcionalidades

- **🔍 Busca inteligente** — Ordena por preço mais barato
- **📅 Datas flexíveis** — Compara preços em ±3 dias
- **🎨 Interface visual** — Tabelas e cards coloridos no terminal
- **🌐 Google Flights** — Abre busca no navegador com 1 clique
- **🎮 Modo interativo** — Bot pergunta passo a passo
- **🏆 Ranking visual** — Destaque para os voos mais baratos

---

## 🔌 Arquitetura

O projeto usa o padrão **Provider** para permitir trocar facilmente a fonte de dados:

```
providers/
├── base.py              # Interface abstrata
├── mock_provider.py     # Dados simulados (ativo)
└── (futuro) amadeus.py  # API Amadeus real
```

Para conectar dados reais, basta criar um novo provider implementando `FlightProvider`.

---

## 📝 Notas

- Os dados atuais são **simulados (mock)** para demonstração
- Os preços simulados variam realisticamente por distância, dia da semana e antecedência
- Para dados reais, considere integrar com SerpApi ou Amadeus API
