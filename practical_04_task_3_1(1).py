"""ПР №4. Завдання 3.1. ThreadPoolExecutor, ProcessPoolExecutor та Future."""

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
import hashlib
import time


def io_bound_task(url: str) -> dict[str, int | str]:
    """Імітує I/O-bound задачу: очікування відповіді від сервера."""
    time.sleep(0.25)
    return {"url": url, "status": 200, "size": len(url) * 42}


def cpu_bound_task(n: int) -> dict[str, int | str]:
    """CPU-bound задача: обчислення SHA-256 для великої кількості значень."""
    hasher = hashlib.sha256()
    for i in range(n):
        hasher.update(str(i).encode("utf-8"))
    return {"n": n, "hash": hasher.hexdigest()[:16]}


def risky_task(value: int) -> float:
    """Задача, яка може згенерувати виключення."""
    if value == 0:
        raise ZeroDivisionError("Ділення на нуль")
    if value < 0:
        raise ValueError(f"Від'ємне значення: {value}")
    return 1000.0 / value


def benchmark_io_bound() -> None:
    """Порівнює послідовне виконання та ThreadPoolExecutor для I/O-bound задач."""
    urls = [f"https://api.example.com/data/{i}" for i in range(20)]

    start = time.perf_counter()
    sequential_results = [io_bound_task(url) for url in urls]
    sequential_time = time.perf_counter() - start

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=5) as executor:
        parallel_results = list(executor.map(io_bound_task, urls))
    parallel_time = time.perf_counter() - start

    print(f"Послідовно: {sequential_time:.3f} сек")
    print(f"ThreadPoolExecutor: {parallel_time:.3f} сек")
    print(f"Кількість результатів: {len(parallel_results)}")
    print(f"Перший результат: {sequential_results[0]}")
    print(f"Прискорення: {sequential_time / parallel_time:.2f}x")


def benchmark_cpu_bound() -> None:
    """Порівнює послідовне виконання та ProcessPoolExecutor для CPU-bound задач."""
    tasks = [60_000] * 8

    start = time.perf_counter()
    sequential_results = [cpu_bound_task(n) for n in tasks]
    sequential_time = time.perf_counter() - start

    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as executor:
        parallel_results = list(executor.map(cpu_bound_task, tasks))
    parallel_time = time.perf_counter() - start

    print(f"Послідовно: {sequential_time:.3f} сек")
    print(f"ProcessPoolExecutor: {parallel_time:.3f} сек")
    print(f"Кількість результатів: {len(parallel_results)}")
    print(f"Перший результат: {sequential_results[0]}")
    print(f"Прискорення: {sequential_time / parallel_time:.2f}x")


def handle_exceptions() -> None:
    """Демонструє обробку виключень через Future.result()."""
    values = [10, 5, 0, -3, 8, 2]

    with ThreadPoolExecutor(max_workers=3) as executor:
        future_to_value = {executor.submit(risky_task, value): value for value in values}

        for future in as_completed(future_to_value):
            value = future_to_value[future]
            try:
                result = future.result()
            except (ZeroDivisionError, ValueError) as error:
                print(f"value={value}: помилка -> {error}")
            else:
                print(f"value={value}: результат -> {result:.2f}")


def main() -> None:
    print("=" * 60)
    print("=== I/O-bound: ThreadPoolExecutor ===")
    print("=" * 60)
    benchmark_io_bound()

    print(f"\n{'=' * 60}")
    print("=== CPU-bound: ProcessPoolExecutor ===")
    print("=" * 60)
    benchmark_cpu_bound()

    print(f"\n{'=' * 60}")
    print("=== Обробка виключень у пулах ===")
    print("=" * 60)
    handle_exceptions()


if __name__ == "__main__":
    main()
