"""Фабрики функций-фильтров для музыкальных треков."""
from collections.abc import Callable, Iterable
from typing import Any

Track = dict[str, Any]
TrackList = list[Track]
TrackFilter = Callable[[TrackList], TrackList]


def create_genre_filter(genre: str) -> TrackFilter:
    """Create a filter that keeps tracks of the given genre."""
    def filter_by_genre(tracks: TrackList) -> TrackList:
        return [track for track in tracks if track["genre"] == genre]
    return filter_by_genre


def create_duration_filter(max_seconds: int | float) -> TrackFilter:
    """Create a filter that keeps tracks no longer than max_seconds."""
    def filter_by_duration(tracks: TrackList) -> TrackList:
        return [track for track in tracks if track["duration"] <= max_seconds]
    return filter_by_duration


def create_bpm_filter(min_bpm: int | float, max_bpm: int | float) -> TrackFilter:
    """Create a filter that keeps tracks within an inclusive BPM range."""
    def filter_by_bpm(tracks: TrackList) -> TrackList:
        return [
            track for track in tracks
            if min_bpm <= track["bpm"] <= max_bpm
        ]
    return filter_by_bpm


def create_pipeline(filters: Iterable[TrackFilter]) -> TrackFilter:
    """Create a function that applies filters sequentially."""
    filters = list(filters)

    def pipeline(tracks: TrackList) -> TrackList:
        result = tracks
        for filter_func in filters:
            result = filter_func(result)
        return result

    return pipeline
