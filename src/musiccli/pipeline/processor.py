"""Класс последовательной обработки музыкальных треков."""
from collections.abc import Callable, Iterable, Iterator
from typing import Any

Track = dict[str, Any]
TrackFilter = Callable[[list[Track]], list[Track]]


class MusicPipeline:
    """Applies registered filters to a list of tracks in order."""

    def __init__(self, filters: Iterable[TrackFilter] | None = None) -> None:
        self._filters = list(filters) if filters is not None else []

    def add_filter(self, filter_func: TrackFilter) -> None:
        """Append a filter to the pipeline."""
        self._filters.append(filter_func)

    def process(self, tracks: list[Track]) -> list[Track]:
        """Apply every filter and print the intermediate result."""
        result = tracks
        for filter_func in self._filters:
            result = filter_func(result)
            print(f"Шаг {filter_func.__name__}: {len(result)} трек(ов)")
        return result

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[TrackFilter]:
        return iter(self._filters)
