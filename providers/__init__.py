"""Pacote de provedores de dados de voos."""

from providers.base import FlightProvider
from providers.mock_provider import MockFlightProvider

__all__ = ["FlightProvider", "MockFlightProvider"]
