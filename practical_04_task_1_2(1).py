"""ПР №4. Завдання 1.2. Паралельні обчислення з multiprocessing."""

import multiprocessing
import os
import time


def is_prime(n: int) -> bool:
    """Перевіряє, чи є число простим."""
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False

    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def sum_primes_in_range(start: int, end: int) -> tuple[int, int, int]:
    """Обчислює суму та кількість простих чисел у діапазоні [start, end)."""
    pid = os.getpid()
    total_sum = 0
    count = 0

    for number in range(start, end):
        if is_prime(number):
            total_sum += number
            count += 1

    return total_sum, count, pid


def split_ranges(total_range: int, num_workers: int) -> list[tuple[int, int]]:
    """Розбиває діапазон [2, total_range) на частини."""
    chunk_size = total_range // num_workers
    ranges = []

    for i in range(num_workers):
        start = 2 if i == 0 else i * chunk_size
        end = total_range if i == num_workers - 1 else (i + 1) * chunk_size
        ranges.append((start, end))

    return ranges


def print_results(results: list[tuple[int, int, int]]) -> None:
    """Виводить результати обчислень по процесах."""
    total_sum = sum(item[0] for item in results)
    total_count = sum(item[1] for item in results)
    pids = sorted({item[2] for item in results})

    print(f"Сума простих чисел: {total_sum}")
    print(f"Кількість простих чисел: {total_count}")
    print(f"PID процесів: {pids}")


def main() -> None:
    # Значення можна збільшити до 1_000_000. Для навчального запуску залишено 300_000.
    total_range = 300_000
    num_workers = min(4, multiprocessing.cpu_count())
    ranges = split_ranges(total_range, num_workers)

    print(f"Діапазон: [2, {total_range})")
    print(f"Кількість процесів: {num_workers}")
    print(f"Частини діапазону: {ranges}")

    start_time = time.perf_counter()
    sequential_results = [sum_primes_in_range(start, end) for start, end in ranges]
    seq_time = time.perf_counter() - start_time

    start_time = time.perf_counter()
    with multiprocessing.Pool(processes=num_workers) as pool:
        parallel_results = pool.starmap(sum_primes_in_range, ranges)
    par_time = time.perf_counter() - start_time

    print("\n=== Послідовне виконання ===")
    print_results(sequential_results)
    print(f"Час: {seq_time:.3f} сек")

    print("\n=== Паралельне виконання multiprocessing.Pool.starmap ===")
    print_results(parallel_results)
    print(f"Час: {par_time:.3f} сек")

    if par_time > 0:
        print(f"\nПрискорення: {seq_time / par_time:.2f}x")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
