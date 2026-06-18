"""ПР №4. Завдання 2.1. Race condition та захист через Lock."""

import random
import threading
import time
from typing import Protocol


class AccountProtocol(Protocol):
    """Спільний інтерфейс для небезпечного та безпечного рахунку."""

    balance: float
    transaction_count: int

    def deposit(self, amount: float) -> None: ...

    def withdraw(self, amount: float) -> bool: ...


class BankAccount:
    """Банківський рахунок без синхронізації. Має race condition."""

    def __init__(self, balance: float = 0.0) -> None:
        self.balance = balance
        self.transaction_count = 0

    def deposit(self, amount: float) -> None:
        """Поповнює рахунок без блокування."""
        current = self.balance
        time.sleep(random.uniform(0.0001, 0.001))
        self.balance = current + amount
        self.transaction_count += 1

    def withdraw(self, amount: float) -> bool:
        """Знімає кошти без блокування."""
        current = self.balance
        time.sleep(random.uniform(0.0001, 0.001))
        if current >= amount:
            self.balance = current - amount
            self.transaction_count += 1
            return True
        return False


class SafeBankAccount:
    """Банківський рахунок із синхронізацією через threading.Lock."""

    def __init__(self, balance: float = 0.0) -> None:
        self.balance = balance
        self.transaction_count = 0
        self._lock = threading.Lock()

    def deposit(self, amount: float) -> None:
        """Поповнює рахунок під захистом Lock."""
        with self._lock:
            current = self.balance
            time.sleep(random.uniform(0.0001, 0.001))
            self.balance = current + amount
            self.transaction_count += 1

    def withdraw(self, amount: float) -> bool:
        """Знімає кошти під захистом Lock."""
        with self._lock:
            current = self.balance
            time.sleep(random.uniform(0.0001, 0.001))
            if current >= amount:
                self.balance = current - amount
                self.transaction_count += 1
                return True
            return False


def deposit_worker(account: AccountProtocol, operations: int, amount: float) -> None:
    """Виконує серію поповнень."""
    for _ in range(operations):
        account.deposit(amount)


def withdraw_worker(account: AccountProtocol, operations: int, amount: float) -> None:
    """Виконує серію зняттів."""
    for _ in range(operations):
        account.withdraw(amount)


def run_transactions(
    account: AccountProtocol,
    deposit_threads: int,
    withdraw_threads: int,
    operations_per_thread: int,
    amount: float,
) -> None:
    """Створює та запускає потоки для транзакцій."""
    threads: list[threading.Thread] = []

    for i in range(deposit_threads):
        threads.append(
            threading.Thread(
                target=deposit_worker,
                args=(account, operations_per_thread, amount),
                name=f"Deposit-{i + 1}",
            )
        )

    for i in range(withdraw_threads):
        threads.append(
            threading.Thread(
                target=withdraw_worker,
                args=(account, operations_per_thread, amount),
                name=f"Withdraw-{i + 1}",
            )
        )

    random.shuffle(threads)

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()


def print_account_result(title: str, account: AccountProtocol, expected_balance: float) -> None:
    """Друкує результат тесту рахунку."""
    print(title)
    print(f"Очікуваний баланс: {expected_balance:.2f}")
    print(f"Фактичний баланс:  {account.balance:.2f}")
    print(f"Кількість транзакцій: {account.transaction_count}")
    print(f"Баланс правильний: {abs(account.balance - expected_balance) < 0.0001}")


def main() -> None:
    initial_balance = 10_000.0
    deposit_threads = 10
    withdraw_threads = 10
    operations_per_thread = 200
    amount = 1.0

    expected_balance = (
        initial_balance
        + deposit_threads * operations_per_thread * amount
        - withdraw_threads * operations_per_thread * amount
    )

    print("=== Тест без синхронізації ===")
    unsafe_account = BankAccount(initial_balance)
    run_transactions(
        unsafe_account,
        deposit_threads,
        withdraw_threads,
        operations_per_thread,
        amount,
    )
    print_account_result("Результат BankAccount:", unsafe_account, expected_balance)

    print("\n=== Тест із синхронізацією через Lock ===")
    safe_account = SafeBankAccount(initial_balance)
    run_transactions(
        safe_account,
        deposit_threads,
        withdraw_threads,
        operations_per_thread,
        amount,
    )
    print_account_result("Результат SafeBankAccount:", safe_account, expected_balance)


if __name__ == "__main__":
    main()
