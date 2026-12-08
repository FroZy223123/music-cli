"""Декораторы для журналирования, подсчёта вызовов и повторов."""
from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def log_calls(func: F) -> F:
    """Print function name, arguments and returned value."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"Вызов {func.__name__}: args={args}, kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"Результат {func.__name__}: {result}")
        return result
    return wrapper  # type: ignore[return-value]


def count_calls(func: F) -> F:
    """Count how many times the decorated function was called."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)
    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def retry(times: int = 3):
    """Retry a function up to ``times`` times after exceptions."""
    if times < 1:
        raise ValueError("times должно быть не меньше 1")

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_error: Exception | None = None
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as error:
                    last_error = error
            assert last_error is not None
            raise last_error
        return wrapper  # type: ignore[return-value]
    return decorator
