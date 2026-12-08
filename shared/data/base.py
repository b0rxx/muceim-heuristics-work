"""Core SOLID abstractions and HTTP download utilities for benchmark fetchers."""

from __future__ import annotations

import gzip
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from shared.core.io import ensure_dir

USER_AGENT = "muceim-heuristics-fetcher/1.0 (+https://github.com/b0rxx/muceim-heuristics-work)"


@dataclass(frozen=True)
class FetchReport:
    """Summary of a dataset fetch operation."""

    domain: str
    target_dir: Path
    downloaded: tuple[str, ...]
    skipped: tuple[str, ...]

    @property
    def total(self) -> int:
        return len(self.downloaded) + len(self.skipped)


@runtime_checkable
class DatasetFetcher(Protocol):
    """Contract implemented by every domain-specific benchmark fetcher."""

    @property
    def domain(self) -> str: ...

    @property
    def target_dir(self) -> Path: ...

    @property
    def default_instances(self) -> tuple[str, ...]: ...

    def fetch(
        self,
        names: list[str] | None = None,
        *,
        force: bool = False,
    ) -> FetchReport: ...


def download_bytes(url: str, timeout: float = 20.0) -> bytes:
    """Download raw bytes from ``url`` using standard library urllib."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def download_with_mirrors(
    urls: list[str],
    dest: Path,
    *,
    force: bool = False,
    decompress_gz: bool = False,
    timeout: float = 20.0,
) -> bool:
    """Download a file to ``dest`` trying candidate URLs in order.

    Returns ``True`` if downloaded, ``False`` if already cached locally.
    Writes atomically via a ``.part`` sibling file to prevent partial downloads.
    """
    if dest.exists() and dest.stat().st_size > 0 and not force:
        return False

    ensure_dir(dest.parent)
    last_err: Exception | None = None
    for url in urls:
        try:
            raw = download_bytes(url, timeout=timeout)
            if decompress_gz or url.endswith(".gz"):
                raw = gzip.decompress(raw)
            tmp = dest.with_suffix(dest.suffix + ".part")
            tmp.write_bytes(raw)
            tmp.replace(dest)
            return True
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Failed to download {dest.name} from all mirrors {urls}: {last_err}") from last_err
