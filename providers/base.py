"""
Interface base abstrata para provedores de dados de voos.
Todos os provedores (mock, Amadeus, SerpApi, etc.) implementam esta interface.
"""

from abc import ABC, abstractmethod
from models import Flight, SearchQuery


class FlightProvider(ABC):
    """Classe base para provedores de dados de voos."""

    @abstractmethod
    def search(self, query: SearchQuery) -> list[Flight]:
        """
        Busca voos com base nos parâmetros da query.
        
        Args:
            query: Parâmetros da busca (origem, destino, datas, etc.)
            
        Returns:
            Lista de voos encontrados, ordenados por preço.
        """
        ...

    @property
    @abstractmethod
    def nome(self) -> str:
        """Nome legível do provedor de dados."""
        ...

    @property
    @abstractmethod
    def descricao(self) -> str:
        """Descrição do provedor."""
        ...
