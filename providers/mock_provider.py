"""
Provedor de dados mock com voos simulados realistas.
Gera voos com companhias brasileiras, preços variáveis e rotas reais.
"""

import random
import hashlib
from datetime import datetime, date, timedelta
from typing import Optional

from models import Flight, FlightLeg, SearchQuery
from providers.base import FlightProvider


# ═══════════════════════════════════════════════════════════════
# Dados de simulação
# ═══════════════════════════════════════════════════════════════

COMPANHIAS_AEREAS = [
    {"nome": "LATAM", "codigo": "LA", "fator_preco": 1.0},
    {"nome": "GOL", "codigo": "G3", "fator_preco": 0.85},
    {"nome": "Azul", "codigo": "AD", "fator_preco": 0.92},
    {"nome": "VOEPASS", "codigo": "2Z", "fator_preco": 0.78},
]

# Distâncias aproximadas entre aeroportos (em km) para calcular duração/preço
DISTANCIAS_KM = {
    ("GRU", "GIG"): 360, ("GRU", "BSB"): 870, ("GRU", "SSA"): 1500,
    ("GRU", "REC"): 2130, ("GRU", "FOR"): 2370, ("GRU", "CNF"): 490,
    ("GRU", "CWB"): 340, ("GRU", "POA"): 850, ("GRU", "FLN"): 490,
    ("GRU", "BEL"): 2470, ("GRU", "MAO"): 2700, ("GRU", "NAT"): 2200,
    ("GRU", "MCZ"): 1950, ("GRU", "LIS"): 8150, ("GRU", "MIA"): 6580,
    ("GRU", "JFK"): 7680, ("GRU", "EZE"): 1700, ("GRU", "SCL"): 2600,
    ("GRU", "CDG"): 9170, ("GRU", "MAD"): 8400, ("GRU", "FCO"): 9070,
    ("GIG", "BSB"): 930, ("GIG", "SSA"): 1200, ("GIG", "REC"): 1870,
    ("GIG", "FOR"): 2100, ("GIG", "CNF"): 340, ("GIG", "CWB"): 680,
    ("GIG", "POA"): 1110, ("GIG", "FLN"): 750, ("GIG", "LIS"): 7940,
    ("BSB", "SSA"): 1060, ("BSB", "REC"): 1650, ("BSB", "FOR"): 1690,
    ("BSB", "CNF"): 620, ("BSB", "CWB"): 1080, ("BSB", "POA"): 1610,
    ("BSB", "MAO"): 1930, ("BSB", "BEL"): 1580,
    ("SSA", "REC"): 680, ("SSA", "FOR"): 1020, ("SSA", "CNF"): 1000,
    ("POA", "FLN"): 380, ("POA", "CWB"): 540, ("CWB", "FLN"): 250,
    ("REC", "FOR"): 630, ("REC", "NAT"): 260, ("REC", "MCZ"): 200,
    ("FOR", "NAT"): 440, ("FOR", "SLZ"): 750,
}

# Horários comuns de partida (hora, minuto)
HORARIOS_PARTIDA = [
    (5, 30), (6, 0), (6, 45), (7, 15), (7, 50),
    (8, 30), (9, 0), (9, 45), (10, 15), (10, 50),
    (11, 30), (12, 0), (13, 15), (14, 0), (14, 45),
    (15, 30), (16, 0), (16, 45), (17, 30), (18, 0),
    (18, 45), (19, 30), (20, 0), (20, 45), (21, 30),
    (22, 0), (22, 45), (23, 15),
]

# Aeroportos de conexão comuns
HUBS_CONEXAO = ["GRU", "BSB", "CNF", "GIG"]


def _obter_distancia(origem: str, destino: str) -> int:
    """Obtém distância entre dois aeroportos (bidirecional)."""
    dist = DISTANCIAS_KM.get((origem, destino)) or DISTANCIAS_KM.get((destino, origem))
    if dist:
        return dist
    # Estimativa para rotas não mapeadas
    return random.randint(500, 3000)


def _gerar_seed(origem: str, destino: str, data: date) -> int:
    """Gera seed determinística baseada na rota e data."""
    chave = f"{origem}-{destino}-{data.isoformat()}"
    return int(hashlib.md5(chave.encode()).hexdigest()[:8], 16)


class MockFlightProvider(FlightProvider):
    """
    Provedor de dados mock que gera voos simulados realistas.
    
    Os preços variam de acordo com:
    - Distância da rota
    - Dia da semana (finais de semana são mais caros)
    - Antecedência (mais perto = mais caro)
    - Companhia aérea (cada uma tem um fator de preço)
    """

    @property
    def nome(self) -> str:
        return "Simulação (Mock)"

    @property
    def descricao(self) -> str:
        return "Dados simulados para demonstração. Preços e horários são fictícios."

    def search(self, query: SearchQuery) -> list[Flight]:
        """Gera voos simulados para a busca."""
        seed = _gerar_seed(query.origem, query.destino, query.data_ida)
        rng = random.Random(seed)
        
        distancia = _obter_distancia(query.origem, query.destino)
        voos = []

        # Gerar entre 5 e 15 voos por busca
        num_voos = rng.randint(5, 15)

        for i in range(num_voos):
            companhia = rng.choice(COMPANHIAS_AEREAS)
            paradas = self._decidir_paradas(rng, distancia)
            
            preco_base = self._calcular_preco_base(
                distancia, query.data_ida, companhia["fator_preco"], rng
            )
            
            # Voos com parada são mais baratos (geralmente)
            if paradas > 0:
                preco_base *= rng.uniform(0.65, 0.85)
            
            # Multiplicar por passageiros
            preco_total = round(preco_base * query.passageiros, 2)

            # Gerar trechos
            trechos, duracao_total = self._gerar_trechos(
                rng, query.origem, query.destino, query.data_ida,
                companhia, paradas, distancia
            )

            voo = Flight(
                trechos=trechos,
                preco=preco_total,
                moeda="BRL",
                duracao_total_minutos=duracao_total,
                paradas=paradas,
                provedor=self.nome,
            )
            voos.append(voo)

        # Ordenar por preço
        voos.sort(key=lambda v: v.preco)
        return voos[:query.max_resultados]

    def _decidir_paradas(self, rng: random.Random, distancia: int) -> int:
        """Decide número de paradas baseado na distância."""
        if distancia < 500:
            # Rota curta: maioria direto
            return rng.choices([0, 1], weights=[85, 15])[0]
        elif distancia < 1500:
            return rng.choices([0, 1], weights=[60, 40])[0]
        elif distancia < 3000:
            return rng.choices([0, 1, 2], weights=[40, 45, 15])[0]
        else:
            # Internacional: mais conexões
            return rng.choices([0, 1, 2], weights=[20, 50, 30])[0]

    def _calcular_preco_base(
        self, distancia: int, data: date, fator_companhia: float, rng: random.Random
    ) -> float:
        """Calcula preço base do voo."""
        # Preço base por km (R$ 0.25 a R$ 0.50 por km)
        preco_km = rng.uniform(0.25, 0.50)
        preco = distancia * preco_km

        # Mínimo de R$ 180
        preco = max(preco, 180.0)

        # Fator dia da semana (sex-dom mais caro)
        dia_semana = data.weekday()
        if dia_semana >= 4:  # Sex, Sáb, Dom
            preco *= rng.uniform(1.15, 1.40)

        # Fator antecedência
        dias_ate_voo = (data - date.today()).days
        if dias_ate_voo < 7:
            preco *= rng.uniform(1.50, 2.20)  # Muito caro em cima da hora
        elif dias_ate_voo < 14:
            preco *= rng.uniform(1.20, 1.50)
        elif dias_ate_voo < 30:
            preco *= rng.uniform(1.05, 1.20)
        elif dias_ate_voo > 60:
            preco *= rng.uniform(0.80, 0.95)  # Desconto por comprar com antecedência

        # Fator companhia
        preco *= fator_companhia

        # Variação aleatória (±10%)
        preco *= rng.uniform(0.90, 1.10)

        return round(preco, 2)

    def _gerar_trechos(
        self,
        rng: random.Random,
        origem: str,
        destino: str,
        data: date,
        companhia: dict,
        paradas: int,
        distancia: int,
    ) -> tuple[list[FlightLeg], int]:
        """Gera os trechos do voo (direto ou com conexão)."""
        horario_base = rng.choice(HORARIOS_PARTIDA)
        partida = datetime(data.year, data.month, data.day, horario_base[0], horario_base[1])

        if paradas == 0:
            # Voo direto
            duracao = self._calcular_duracao(distancia, rng)
            chegada = partida + timedelta(minutes=duracao)

            trecho = FlightLeg(
                companhia=companhia["nome"],
                numero_voo=f"{companhia['codigo']}{rng.randint(1000, 9999)}",
                aeroporto_origem=origem,
                aeroporto_destino=destino,
                horario_partida=partida,
                horario_chegada=chegada,
                duracao_minutos=duracao,
            )
            return [trecho], duracao
        else:
            # Voo com conexão(ões)
            trechos = []
            duracao_total = 0
            ponto_atual = origem
            hora_atual = partida

            # Escolher pontos de conexão
            conexoes = []
            hubs_disponiveis = [h for h in HUBS_CONEXAO if h != origem and h != destino]
            for _ in range(paradas):
                if hubs_disponiveis:
                    hub = rng.choice(hubs_disponiveis)
                    hubs_disponiveis.remove(hub)
                    conexoes.append(hub)

            pontos = [origem] + conexoes + [destino]

            for idx in range(len(pontos) - 1):
                orig = pontos[idx]
                dest = pontos[idx + 1]
                dist_trecho = _obter_distancia(orig, dest)
                duracao_trecho = self._calcular_duracao(dist_trecho, rng)

                chegada_trecho = hora_atual + timedelta(minutes=duracao_trecho)

                trecho = FlightLeg(
                    companhia=companhia["nome"],
                    numero_voo=f"{companhia['codigo']}{rng.randint(1000, 9999)}",
                    aeroporto_origem=orig,
                    aeroporto_destino=dest,
                    horario_partida=hora_atual,
                    horario_chegada=chegada_trecho,
                    duracao_minutos=duracao_trecho,
                )
                trechos.append(trecho)

                duracao_total += duracao_trecho

                # Tempo de conexão (45min a 2h30)
                if idx < len(pontos) - 2:
                    conexao = rng.randint(45, 150)
                    hora_atual = chegada_trecho + timedelta(minutes=conexao)
                    duracao_total += conexao

            return trechos, duracao_total

    def _calcular_duracao(self, distancia: int, rng: random.Random) -> int:
        """Calcula duração do voo em minutos baseado na distância."""
        # Velocidade média de cruzeiro: 800-900 km/h
        velocidade = rng.uniform(750, 870)
        duracao_voo = (distancia / velocidade) * 60

        # Tempo adicional (taxi, decolagem, pouso): 30-50 min
        tempo_extra = rng.randint(30, 50)

        return int(duracao_voo + tempo_extra)
