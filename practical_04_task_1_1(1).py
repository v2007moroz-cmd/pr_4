"""ПР №4. Завдання 1.1. Створення та керування потоками в Python."""

import threading
import time


def download_simulation(file_name: str, size_mb: float) -> dict[str, str | float]:
    """Імітує завантаження файлу як I/O-bound задачу."""
    thread_name = threading.current_thread().name
    print(f"[{thread_name}] Початок завантаження '{file_name}' ({size_mb} MB)")

    time.sleep(size_mb * 0.35)

    print(f"[{thread_name}] Завершено завантаження '{file_name}'")
    return {"file": file_name, "size": size_mb, "thread": thread_name}


class MonitorThread(threading.Thread):
    """Демон-потік для періодичного моніторингу активних потоків."""

    def __init__(self, interval: float = 0.5) -> None:
        super().__init__(name="Monitor", daemon=True)
        self.interval = interval
        self._stop_event = threading.Event()

    def run(self) -> None:
        """Виконується при запуску потоку через start()."""
        while not self._stop_event.is_set():
            print(f"[Monitor] Активних потоків: {threading.active_count()}")
            time.sleep(self.interval)

    def stop(self) -> None:
        """Сигналізує демон-потоку про завершення."""
        self._stop_event.set()


def run_sequential(files: list[tuple[str, float]]) -> float:
    """Виконує завантаження файлів послідовно."""
    start = time.perf_counter()
    for file_name, size_mb in files:
        download_simulation(file_name, size_mb)
    return time.perf_counter() - start


def run_parallel(files: list[tuple[str, float]]) -> float:
    """Виконує завантаження файлів паралельно у потоках."""
    monitor = MonitorThread(interval=0.6)
    monitor.start()

    threads: list[threading.Thread] = []
    for file_name, size_mb in files:
        thread = threading.Thread(
            target=download_simulation,
            args=(file_name, size_mb),
            name=f"Downloader-{file_name}",
        )
        threads.append(thread)

    start = time.perf_counter()

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    elapsed = time.perf_counter() - start
    monitor.stop()
    monitor.join(timeout=1.0)
    return elapsed


def main() -> None:
    files = [
        ("data.csv", 2.5),
        ("report.pdf", 1.0),
        ("image.png", 0.5),
        ("archive.zip", 4.0),
        ("log.txt", 0.3),
    ]

    print("=== Послідовне виконання ===")
    sequential_time = run_sequential(files)

    print("\n=== Паралельне виконання через threading.Thread ===")
    parallel_time = run_parallel(files)

    print("\n=== Результати ===")
    print(f"Послідовно: {sequential_time:.2f} сек")
    print(f"Паралельно: {parallel_time:.2f} сек")
    print(f"Прискорення: {sequential_time / parallel_time:.2f}x")


if __name__ == "__main__":
    main()
