"""
Motor de busca de voos.
Coordena provedores, busca flexível e ordenação de resultados.
"""

import time
from datetime import date, timedelta
from typing import Optional

from models import SearchQuery, SearchResult, Flight, DatePrice
from providers.base import FlightProvider
from config import DIAS_FLEXIBILIDADE


class SearchEngine:
    """
    Motor de busca que coordena provedores de dados e aplica lógica de busca.
    
    Funcionalidades:
    - Busca simples por rota e data
    - Busca flexível (±N dias)
    - Ordenação por preço
    - Consolidação de resultados
    """

    def __init__(self, provider: FlightProvider):
        self.provider = provider

    def buscar(self, query: SearchQuery) -> SearchResult:
        """
        Executa busca de voos.
        Se query.flexivel=True, busca múltiplas datas.
        """
        inicio = time.time()

        if query.flexivel:
            resultado = self._busca_flexivel(query)
        else:
            resultado = self._busca_simples(query)

        resultado.tempo_busca_segundos = round(time.time() - inicio, 2)
        return resultado

    def _busca_simples(self, query: SearchQuery) -> SearchResult:
        """Busca voos para uma data específica."""
        voos = self.provider.search(query)
        
        # Ordenar por preço
        voos.sort(key=lambda v: v.preco)
        
        # Limitar resultados
        voos = voos[:query.max_resultados]

        return SearchResult(
            query=query,
            voos=voos,
        )

    def _busca_flexivel(self, query: SearchQuery) -> SearchResult:
        """
        Busca voos em múltiplas datas (±dias ao redor da data de ida).
        Retorna os voos da data mais barata + comparativo de preços.
        """
        datas = query.datas_flexiveis(DIAS_FLEXIBILIDADE)
        
        todos_voos: list[Flight] = []
        precos_por_data: list[DatePrice] = []

        for data_busca in datas:
            # Criar query para esta data
            query_data = query.model_copy(update={
                "data_ida": data_busca,
                "flexivel": False,  # Evitar recursão
            })

            # Ajustar data_volta proporcionalmente se existir
            if query.data_volta:
                diferenca = query.data_volta - query.data_ida
                query_data = query_data.model_copy(update={
                    "data_volta": data_busca + diferenca,
                })

            voos = self.provider.search(query_data)
            
            if voos:
                preco_min = min(v.preco for v in voos)
                precos_por_data.append(DatePrice(
                    data=data_busca,
                    preco_minimo=preco_min,
                    quantidade_voos=len(voos),
                ))
                todos_voos.extend(voos)

        # Encontrar a data mais barata
        if precos_por_data:
            data_mais_barata = min(precos_por_data, key=lambda dp: dp.preco_minimo)
            # Filtrar voos da melhor data
            voos_melhor_data = [
                v for v in todos_voos
                if v.horario_partida.date() == data_mais_barata.data
            ]
            voos_melhor_data.sort(key=lambda v: v.preco)
            voos_resultado = voos_melhor_data[:query.max_resultados]
        else:
            voos_resultado = []

        return SearchResult(
            query=query,
            voos=voos_resultado,
            precos_por_data=sorted(precos_por_data, key=lambda dp: dp.data),
        )
