"""SOLID dataset fetchers keeping external benchmark files out of Git."""

from shared.data.base import DatasetFetcher, FetchReport
from shared.data.fetchers import (
    FETCHERS,
    ChaoTOPFetcher,
    CVRPLIBFetcher,
    ORLibraryPortfolioFetcher,
    PisingerKnapsackFetcher,
    TaillardPFSPFetcher,
    TSPLIBFetcher,
    fetch_domain,
    get_fetcher,
)

__all__ = [
    "FETCHERS",
    "CVRPLIBFetcher",
    "ChaoTOPFetcher",
    "DatasetFetcher",
    "FetchReport",
    "ORLibraryPortfolioFetcher",
    "PisingerKnapsackFetcher",
    "TSPLIBFetcher",
    "TaillardPFSPFetcher",
    "fetch_domain",
    "get_fetcher",
]
