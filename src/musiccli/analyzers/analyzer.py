"""Класс плейлиста с возможностью применения фильтров и историей."""
from collections.abc import Callable
from typing import Any

Track = dict[str, Any]
TrackFilter = Callable[[list[Track]], list[Track]]


class Playlist:
    """Хранит список треков и историю применённых фильтров."""

    def __init__(self, tracks: list[Track]) -> None:
        self._tracks = tracks.copy()
        self._history: list[str] = []

    def __call__(self, filter_func: TrackFilter) -> list[Track]:
        """Apply a filter, update playlist and remember its name."""
        self._tracks = filter_func(self._tracks)
        self._history.append(filter_func.__name__)
        return self._tracks

    def __len__(self) -> int:
        return len(self._tracks)

    def __str__(self) -> str:
        titles = [track["title"] for track in self._tracks[:3]]
        preview = ", ".join(titles)
        if len(self._tracks) > 3:
            preview += ", ..."
        return f"Playlist ({len(self._tracks)} треков): {preview}"

    def history(self) -> list[str]:
        """Return a copy of the filter history."""
        return self._history.copy()
