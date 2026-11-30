"""Моделювання виконання арифметичного виразу в ПКС Dataflow"""

from argparse import ArgumentParser
from fractions import Fraction
from heapq import heapify, heappop, heappush

from helpers import print_errors
from lab_1 import ArithmeticAnalyzer
from lab_2 import TreeNode


OPERATORS = "+-*/"


class Dataflow:
    def __init__(self, processor_count: int, operation_times: dict):
        if processor_count < 1:
            raise ValueError("Кількість процесорів має бути додатною.")
        self.processor_count = processor_count
        try:
            self.operation_times = {
                operator: Fraction(operation_times[operator]) for operator in OPERATORS
            }
        except (KeyError, ValueError, ZeroDivisionError):
            raise ValueError("Задайте додатний час для кожної операції +, -, * та /.") from None
        if min(self.operation_times.values()) <= 0:
            raise ValueError("Час кожної операції має бути додатним.")

    def schedule(self, tree: TreeNode) -> list:
        operations = [node for lvl in tree.build_levels() for node in lvl]
        operation_idx = {node: idx for idx, node in enumerate(operations)}
        parents = {}
        waiting = {}
        path_time = {}

        # Час від операції до кореня задає пріоритет серед готових операцій
        for node in reversed(operations):
            path_time[node] = self.operation_times[node.txt] + path_time.get(parents.get(node), 0)
            waiting[node] = 0
            for child in node.children:
                if child.children:
                    parents[child] = node
                    waiting[node] += 1

        ready = [(-path_time[node], operation_idx[node]) for node in operations if waiting[node] == 0]
        heapify(ready)
        free_processors = list(range(1, min(self.processor_count, len(operations)) + 1))
        running = []
        schedule = []
        time = Fraction(0)

        while ready or running:
            while ready and free_processors:
                _, idx = heappop(ready)
                node = operations[idx]
                processor = heappop(free_processors)
                finish = time + self.operation_times[node.txt]
                schedule.append((processor, node, time, finish))
                heappush(running, (finish, processor, node))

            # Переходимо до найближчого завершення й передаємо готові результати
            time = running[0][0]
            while running and running[0][0] == time:
                _, processor, node = heappop(running)
                heappush(free_processors, processor)
                parent = parents.get(node)
                if parent is not None:
                    waiting[parent] -= 1
                    if waiting[parent] == 0:
                        heappush(ready, (-path_time[parent], operation_idx[parent]))
        return schedule


def main() -> None:
    parser = ArgumentParser(description="Модель ПКС Dataflow")
    parser.add_argument("-p", "--processors", type=int, default=2, help="кількість процесорів")
    parser.add_argument(
        "--times", nargs=4, default=("1", "1", "2", "4"),
        metavar=("ADD", "SUB", "MUL", "DIV"), help="час операцій +, -, * та / відповідно",
    )
    parser.add_argument("expression", nargs="*", help="арифметичний вираз")
    args = parser.parse_args()

    try:
        system = Dataflow(args.processors, dict(zip(OPERATORS, args.times)))
    except ValueError as error:
        parser.error(str(error))

    math_expression = " ".join(args.expression)
    if not args.expression:
        try:
            math_expression = input("Введіть арифметичний вираз: ")
        except EOFError:
            math_expression = ""

    analyzer = ArithmeticAnalyzer(math_expression)
    errors = analyzer.analyze()
    if errors:
        print(f"Помилок: {len(errors)}")
        print_errors(errors)
    else:
        tree = TreeNode.from_tokens(analyzer.tokens).parallel_tree()
        schedule = system.schedule(tree)
        print(f"Паралельна форма — {tree.to_expression()}")
        print(f"Кількість процесорів — {system.processor_count}")
        times = ", ".join(f"{operator} {time}" for operator, time in system.operation_times.items())
        print(f"Час операцій — {times}")

        results = {}
        for idx, (processor, node, start, finish) in enumerate(schedule, start=1):
            operands = [results.get(child, child.txt) for child in node.children]
            if len(operands) == 1:
                operation = f"{node.txt}{operands[0]}"
            else:
                operation = f"{operands[0]} {node.txt} {operands[1]}"
            results[node] = f"[{idx}]"
            print(f"{start}–{finish} | P{processor} | {results[node]} = {operation}")

        sequential_time = sum(finish - start for _, _, start, finish in schedule)
        parallel_time = max((finish for _, _, _, finish in schedule), default=0)
        print(f"Послідовний час T1 — {sequential_time}")
        print(f"Паралельний час Tp — {parallel_time}")
        if parallel_time:
            speedup = sequential_time / parallel_time
            efficiency = speedup / system.processor_count
            print(f"Коефіцієнт прискорення — {speedup:.2f}")
            print(f"Ефективність — {efficiency:.2%}")
        else:
            print("Коефіцієнт прискорення та ефективність — не визначені")


if __name__ == "__main__":
    main()
