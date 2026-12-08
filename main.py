from pathlib import Path
import argparse
import json
import logging
import sys
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from musiccli.factories.transformers import (  # noqa: E402
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)
from musiccli.decorators.tools import count_calls, log_calls, retry  # noqa: E402
from musiccli.analyzers.analyzer import Playlist  # noqa: E402
from musiccli.pipeline.processor import MusicPipeline  # noqa: E402


def configure_logging(verbose: bool, log_file: Path) -> None:
    """Configure console and file logging."""
    log_file.parent.mkdir(parents=True, exist_ok=True)
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_file, encoding="utf-8"),
        ],
        force=True,
    )


@retry(times=3)
def load_tracks(input_path: Path) -> list[dict[str, Any]]:
    """Load a JSON array of track objects from disk."""
    if not input_path.exists():
        raise FileNotFoundError(f"Файл не найден: {input_path}")
    if not input_path.is_file():
        raise OSError(f"Путь не является файлом: {input_path}")
    raw = input_path.read_text(encoding="utf-8")
    if not raw.strip():
        logging.getLogger(__name__).warning("Входной файл пуст: %s", input_path)
        return []
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Корневой элемент JSON должен быть списком")
    required = {"title", "genre", "duration", "bpm"}
    for index, track in enumerate(data):
        if not isinstance(track, dict):
            raise ValueError(f"Элемент {index} должен быть объектом")
        missing = required - track.keys()
        if missing:
            raise ValueError(
                f"В треке {index} отсутствуют поля: {', '.join(sorted(missing))}"
            )
        if not isinstance(track["title"], str) or not isinstance(track["genre"], str):
            raise ValueError(f"Поля title и genre в треке {index} должны быть строками")
        if not isinstance(track["duration"], (int, float)) or isinstance(track["duration"], bool):
            raise ValueError(f"Поле duration в треке {index} должно быть числом")
        if not isinstance(track["bpm"], (int, float)) or isinstance(track["bpm"], bool):
            raise ValueError(f"Поле bpm в треке {index} должно быть числом")
    return data


def save_tracks(tracks: list[dict[str, Any]], output_path: Path) -> None:
    """Write tracks to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(tracks, ensure_ascii=False, indent=4) + "\n",
        encoding="utf-8",
    )


def build_filters(args: argparse.Namespace):
    filters = []
    if args.genre is not None:
        filters.append(create_genre_filter(args.genre))
    if args.max_seconds is not None:
        filters.append(create_duration_filter(args.max_seconds))
    if args.bpm is not None:
        filters.append(create_bpm_filter(args.bpm[0], args.bpm[1]))
    return filters


def print_stats(tracks: list[dict[str, Any]]) -> None:
    """Print a compact summary of a playlist."""
    print(f"Количество треков: {len(tracks)}")
    if not tracks:
        print("Нет данных для расчёта статистики.")
        return
    genres = sorted({track["genre"] for track in tracks})
    durations = [float(track["duration"]) for track in tracks]
    bpms = [float(track["bpm"]) for track in tracks]
    print(f"Жанры: {', '.join(genres)}")
    print(f"Средняя длительность: {sum(durations) / len(durations):.1f} сек.")
    print(f"Минимальная длительность: {min(durations):g} сек.")
    print(f"Максимальная длительность: {max(durations):g} сек.")
    print(f"Диапазон BPM: {min(bpms):g}–{max(bpms):g}")


@log_calls
@count_calls
def run_processing(tracks: list[dict[str, Any]], filters: list) -> list[dict[str, Any]]:
    """Run the selected filters as a single processing pipeline."""
    processor = MusicPipeline(filters)
    return processor.process(tracks)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Обработка музыкального плейлиста из JSON-файла."
    )
    parser.add_argument("-i", "--input", type=Path, default=Path("data/input.json"))
    parser.add_argument("-o", "--output", type=Path, default=Path("data/output.json"))
    parser.add_argument(
        "-m", "--mode", choices=("process", "analyze", "stats"), default="process"
    )
    parser.add_argument("--genre", type=str, help="Оставить треки указанного жанра")
    parser.add_argument("--max-seconds", type=int, help="Максимальная длительность трека")
    parser.add_argument(
        "--bpm", nargs=2, type=int, metavar=("MIN", "MAX"),
        help="Оставить треки в заданном диапазоне BPM",
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.add_argument("--log-file", type=Path, default=Path("data/app.log"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    configure_logging(args.verbose, args.log_file)
    logger = logging.getLogger("musiccli")
    try:
        tracks = load_tracks(args.input)
        filters = build_filters(args)
        if args.mode == "process":
            result = run_processing(tracks, filters)
            save_tracks(result, args.output)
            print(f"Обработано треков: {len(tracks)}")
            print(f"Сохранено треков: {len(result)}")
            print(f"Результат записан в: {args.output}")
            logger.info("Результат сохранён: %s", args.output)
        elif args.mode == "analyze":
            playlist = Playlist(tracks)
            for filter_func in filters:
                playlist(filter_func)
            print(playlist)
            print(f"Количество треков: {len(playlist)}")
            print(f"История фильтров: {playlist.history()}")
        else:
            print_stats(tracks)
        return 0
    except FileNotFoundError as error:
        logger.error("%s", error)
        return 2
    except (json.JSONDecodeError, ValueError) as error:
        logger.error("Некорректные входные данные: %s", error)
        return 3
    except (OSError, UnicodeError) as error:
        logger.error("Ошибка файловой операции: %s", error)
        return 4
    except Exception:
        logger.exception("Непредвиденная ошибка")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
