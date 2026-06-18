"""ПР №4. Завдання 3.2. Queue, Producer-Consumer та виявлення дедлоків."""

import queue
import random
import threading
import time


class Task:
    """Завдання для обробки споживачами."""

    def __init__(self, task_id: int, data: str, priority: int = 0) -> None:
        self.task_id = task_id
        self.data = data
        self.priority = priority
        self.created_at = time.time()

    def __repr__(self) -> str:
        return f"Task(id={self.task_id}, priority={self.priority})"


def producer(task_queue: queue.Queue, num_tasks: int, producer_id: int) -> None:
    """Виробник створює завдання та поміщає їх у чергу."""
    for i in range(num_tasks):
        task = Task(
            task_id=producer_id * 100 + i,
            data=f"Дані від виробника {producer_id}, пакет {i}",
            priority=random.randint(1, 5),
        )
        task_queue.put(task)
        print(f"[Виробник-{producer_id}] Створено {task}")
        time.sleep(random.uniform(0.05, 0.2))

    print(f"[Виробник-{producer_id}] Завершив створення задач")


def consumer(
    task_queue: queue.Queue,
    consumer_id: int,
    results: list[dict[str, float | int | str]],
    results_lock: threading.Lock,
) -> None:
    """Споживач бере завдання з черги та обробляє їх."""
    while True:
        try:
            task = task_queue.get(timeout=2.0)
        except queue.Empty:
            print(f"  [Споживач-{consumer_id}] Черга порожня, завершення")
            break

        if task is None:
            task_queue.task_done()
            print(f"  [Споживач-{consumer_id}] Отримав сигнал завершення")
            break

        processing_time = random.uniform(0.1, 0.4)
        print(f"  [Споживач-{consumer_id}] Обробляє {task}")
        time.sleep(processing_time)

        result = {
            "consumer": consumer_id,
            "task_id": task.task_id,
            "processing_time": processing_time,
            "age": time.time() - task.created_at,
        }

        with results_lock:
            results.append(result)

        task_queue.task_done()


def producer_consumer_demo() -> None:
    """Демонструє патерн Producer-Consumer з queue.Queue."""
    task_queue: queue.Queue = queue.Queue(maxsize=5)
    results: list[dict[str, float | int | str]] = []
    results_lock = threading.Lock()

    num_producers = 2
    num_consumers = 3
    tasks_per_producer = 5

    producer_threads = [
        threading.Thread(
            target=producer,
            args=(task_queue, tasks_per_producer, producer_id),
            name=f"Producer-{producer_id}",
        )
        for producer_id in range(1, num_producers + 1)
    ]

    consumer_threads = [
        threading.Thread(
            target=consumer,
            args=(task_queue, consumer_id, results, results_lock),
            name=f"Consumer-{consumer_id}",
        )
        for consumer_id in range(1, num_consumers + 1)
    ]

    start = time.perf_counter()

    for thread in consumer_threads:
        thread.start()

    for thread in producer_threads:
        thread.start()

    for thread in producer_threads:
        thread.join()

    for _ in range(num_consumers):
        task_queue.put(None)

    task_queue.join()

    for thread in consumer_threads:
        thread.join()

    elapsed = time.perf_counter() - start
    processed_count = len(results)
    average_time = (
        sum(float(item["processing_time"]) for item in results) / processed_count
        if processed_count
        else 0.0
    )

    print("\n=== Результати Producer-Consumer ===")
    print(f"Створено задач: {num_producers * tasks_per_producer}")
    print(f"Оброблено задач: {processed_count}")
    print(f"Середній час обробки: {average_time:.3f} сек")
    print(f"Загальний час: {elapsed:.3f} сек")


def deadlock_demo() -> None:
    """Демонструє потенційний дедлок та безпечну версію."""
    lock_a = threading.Lock()
    lock_b = threading.Lock()
    deadlock_detected = threading.Event()

    def worker_1() -> None:
        lock_a.acquire()
        print("[Worker-1] Захопив Lock A")
        time.sleep(0.1)

        acquired = lock_b.acquire(timeout=1.5)
        if not acquired:
            print("[Worker-1] ДЕДЛОК: не вдалося захопити Lock B")
            deadlock_detected.set()
            lock_a.release()
            return

        print("[Worker-1] Захопив Lock B")
        lock_b.release()
        lock_a.release()

    def worker_2() -> None:
        lock_b.acquire()
        print("[Worker-2] Захопив Lock B")
        time.sleep(0.1)

        acquired = lock_a.acquire(timeout=1.5)
        if not acquired:
            print("[Worker-2] ДЕДЛОК: не вдалося захопити Lock A")
            deadlock_detected.set()
            lock_b.release()
            return

        print("[Worker-2] Захопив Lock A")
        lock_a.release()
        lock_b.release()

    def safe_worker(name: str) -> None:
        """Безпечна версія: обидва потоки беруть замки в одному порядку A -> B."""
        with lock_a:
            print(f"[{name}] Захопив Lock A")
            time.sleep(0.1)
            with lock_b:
                print(f"[{name}] Захопив Lock B")
                time.sleep(0.1)
        print(f"[{name}] Завершив роботу без дедлоку")

    print("=== Спроба з потенційним дедлоком ===")
    t1 = threading.Thread(target=worker_1, name="Worker-1")
    t2 = threading.Thread(target=worker_2, name="Worker-2")
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    if deadlock_detected.is_set():
        print(">>> Дедлок виявлено. Timeout не дав програмі зависнути.\n")
    else:
        print(">>> Дедлок цього разу не виник.\n")

    print("=== Безпечна версія: однаковий порядок замків A -> B ===")
    safe1 = threading.Thread(target=safe_worker, args=("SafeWorker-1",))
    safe2 = threading.Thread(target=safe_worker, args=("SafeWorker-2",))
    safe1.start()
    safe2.start()
    safe1.join()
    safe2.join()
    print(">>> Безпечна версія завершена без дедлоку")


def main() -> None:
    print("=" * 60)
    print("=== Патерн Producer-Consumer ===")
    print("=" * 60)
    producer_consumer_demo()

    print(f"\n{'=' * 60}")
    print("=== Демонстрація дедлоку ===")
    print("=" * 60)
    deadlock_demo()


if __name__ == "__main__":
    main()
