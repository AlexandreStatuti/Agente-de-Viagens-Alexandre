"""
Modelos de dados para o Agente de Busca de Voos Baratos.
Usa Pydantic v2 para validação e serialização.
"""

from pydantic import BaseModel, Field
from datetime import datetime, date, timedelta
from enum import StrEnum
from typing import Optional


class CabinClass(StrEnum):
    """Classe da cabine do voo."""
    ECONOMICA = "economica"
    EXECUTIVA = "executiva"
    PRIMEIRA = "primeira"


class TripType(StrEnum):
    """Tipo de viagem."""
    IDA = "ida"
    IDA_VOLTA = "ida_volta"


class FlightLeg(BaseModel):
    """Representa um trecho individual de voo."""
    companhia: str = Field(description="Nome da companhia aérea")
    numero_voo: str = Field(description="Número do voo (ex: LA3456)")
    aeroporto_origem: str = Field(description="Código IATA do aeroporto de origem")
    aeroporto_destino: str = Field(description="Código IATA do aeroporto de destino")
    horario_partida: datetime = Field(description="Horário de partida")
    horario_chegada: datetime = Field(description="Horário de chegada")
    duracao_minutos: int = Field(gt=0, description="Duração do trecho em minutos")

    @property
    def duracao_formatada(self) -> str:
        """Retorna a duração formatada como '2h30m'."""
        horas = self.duracao_minutos // 60
        minutos = self.duracao_minutos % 60
        return f"{horas}h{minutos:02d}m"


class Flight(BaseModel):
    """Representa um voo completo (pode ter múltiplos trechos/conexões)."""
    trechos: list[FlightLeg] = Field(description="Lista de trechos do voo")
    preco: float = Field(gt=0, description="Preço total em BRL")
    moeda: str = Field(default="BRL", description="Moeda do preço")
    duracao_total_minutos: int = Field(gt=0, description="Duração total em minutos")
    paradas: int = Field(ge=0, description="Número de paradas/conexões")
    provedor: str = Field(description="Nome do provedor de dados")
    data_pesquisa: datetime = Field(default_factory=datetime.now, description="Data/hora da pesquisa")

    @property
    def duracao_total_formatada(self) -> str:
        """Retorna a duração total formatada como '8h30m'."""
        horas = self.duracao_total_minutos // 60
        minutos = self.duracao_total_minutos % 60
        return f"{horas}h{minutos:02d}m"

    @property
    def companhia_principal(self) -> str:
        """Retorna a companhia aérea do primeiro trecho."""
        return self.trechos[0].companhia if self.trechos else "N/A"

    @property
    def numero_voo_principal(self) -> str:
        """Retorna o número do voo do primeiro trecho."""
        return self.trechos[0].numero_voo if self.trechos else "N/A"

    @property
    def horario_partida(self) -> datetime:
        """Retorna o horário de partida do primeiro trecho."""
        return self.trechos[0].horario_partida

    @property
    def horario_chegada(self) -> datetime:
        """Retorna o horário de chegada do último trecho."""
        return self.trechos[-1].horario_chegada

    @property
    def preco_formatado(self) -> str:
        """Retorna o preço formatado em BRL."""
        return f"R$ {self.preco:,.2f}"


class SearchQuery(BaseModel):
    """Parâmetros de busca de voos."""
    origem: str = Field(min_length=3, max_length=3, description="Código IATA de origem")
    destino: str = Field(min_length=3, max_length=3, description="Código IATA de destino")
    data_ida: date = Field(description="Data de ida")
    data_volta: Optional[date] = Field(default=None, description="Data de volta (None = só ida)")
    passageiros: int = Field(default=1, ge=1, le=9, description="Número de passageiros")
    classe: CabinClass = Field(default=CabinClass.ECONOMICA, description="Classe da cabine")
    flexivel: bool = Field(default=False, description="Buscar datas flexíveis (±3 dias)")
    max_resultados: int = Field(default=10, ge=1, le=50, description="Máximo de resultados")

    @property
    def tipo_viagem(self) -> TripType:
        """Retorna o tipo de viagem baseado na presença de data_volta."""
        return TripType.IDA_VOLTA if self.data_volta else TripType.IDA

    @property
    def tipo_viagem_label(self) -> str:
        """Label legível do tipo de viagem."""
        return "Ida e Volta" if self.data_volta else "Só Ida"

    def datas_flexiveis(self, dias: int = 3) -> list[date]:
        """Retorna lista de datas alternativas (±dias ao redor da data de ida)."""
        datas = []
        for delta in range(-dias, dias + 1):
            nova_data = self.data_ida + timedelta(days=delta)
            if nova_data >= date.today():
                datas.append(nova_data)
        return sorted(datas)


class DatePrice(BaseModel):
    """Preço mais barato encontrado para uma data específica."""
    data: date
    preco_minimo: float
    quantidade_voos: int


class SearchResult(BaseModel):
    """Resultado completo de uma busca de voos."""
    query: SearchQuery = Field(description="Parâmetros da busca original")
    voos: list[Flight] = Field(default_factory=list, description="Lista de voos encontrados")
    precos_por_data: list[DatePrice] = Field(
        default_factory=list,
        description="Preços mínimos por data (busca flexível)"
    )
    tempo_busca_segundos: float = Field(default=0.0, description="Tempo de execução da busca")

    @property
    def voo_mais_barato(self) -> Optional[Flight]:
        """Retorna o voo mais barato encontrado."""
        return self.voos[0] if self.voos else None

    @property
    def total_encontrados(self) -> int:
        """Total de voos encontrados."""
        return len(self.voos)

    @property
    def data_mais_barata(self) -> Optional[DatePrice]:
        """Retorna a data com o preço mais barato (busca flexível)."""
        if not self.precos_por_data:
            return None
        return min(self.precos_por_data, key=lambda dp: dp.preco_minimo)
