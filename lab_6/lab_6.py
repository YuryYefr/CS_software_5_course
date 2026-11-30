"""Вибір паралельної форми арифметичного виразу для ПКС Dataflow"""

from argparse import ArgumentParser
from fractions import Fraction

from helpers import print_errors, print_table
from lab_1 import ArithmeticAnalyzer
from lab_2 import TreeNode
from lab_3 import ExpressionExpander
from lab_4 import ExpressionReorderer
from lab_5 import OPERATORS, Dataflow


class ParallelFormSearch:
    def __init__(self, system: Dataflow):
        self.system = system

    @staticmethod
    def trees_from_labs(tree: TreeNode) -> list[TreeNode]:
        forms = ExpressionExpander(tree).forms() + ExpressionReorderer(tree).forms()
        trees = [tree, tree.parallel_tree()]
        for expression in dict.fromkeys(forms):
            tokens, _ = ArithmeticAnalyzer.tokenize(expression)
            variant = TreeNode.from_tokens(tokens)
            trees.extend((variant, variant.parallel_tree()))
        return trees

    def _time_bound(self, tree: TreeNode) -> tuple[Fraction, Fraction]:
        finish_times = {}
        sequential_time = Fraction(0)
        for lvl in tree.build_levels():
            for node in lvl:
                duration = self.system.operation_times[node.txt]
                sequential_time += duration
                finish_times[node] = duration + max(finish_times.get(child, 0) for child in node.children)
        critical_path = finish_times.get(tree, Fraction(0))
        bound = max(critical_path, sequential_time / self.system.processor_count)
        return sequential_time, bound

    def _parallel_time(self, tree: TreeNode) -> Fraction:
        schedule = self.system.schedule(tree)
        return max((finish for _, _, _, finish in schedule), default=Fraction(0))

    def compare(self, trees: list[TreeNode]) -> tuple[list, list[int], int]:
        candidates = {}
        for tree in trees:
            candidates.setdefault(tree.to_expression(), tree)

        ordered = []
        for expression, tree in candidates.items():
            sequential_time, bound = self._time_bound(tree)
            ordered.append((bound, sequential_time, expression, tree))
        ordered.sort(key=lambda item: (item[0], item[1]))

        measured = []
        best_time = None
        for bound, _, _, tree in ordered:
            if best_time is not None and bound > best_time:
                break
            parallel_time = self._parallel_time(tree)
            measured.append(parallel_time)
            if best_time is None or parallel_time < best_time:
                best_time = parallel_time

        # Решту форм моделюємо для повної таблиці
        rows = []
        for idx, (bound, sequential_time, expression, tree) in enumerate(ordered):
            parallel_time = measured[idx] if idx < len(measured) else self._parallel_time(tree)
            speedup = sequential_time / parallel_time if parallel_time else None
            efficiency = speedup / self.system.processor_count if speedup is not None else None
            rows.append((expression, sequential_time, bound, parallel_time, speedup, efficiency))

        best_rows = [idx for idx, row in enumerate(rows, start=1) if row[3] == best_time]
        return rows, best_rows, len(measured)


def main() -> None:
    parser = ArgumentParser(description="Вибір паралельної форми для ПКС Dataflow")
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
        print_errors(errors)
    else:
        tree = TreeNode.from_tokens(analyzer.tokens)
        search = ParallelFormSearch(system)
        rows, best_rows, search_count = search.compare(search.trees_from_labs(tree))

        print("ПКС — Dataflow")
        print(f"Кількість процесорів — {system.processor_count}")
        times = ", ".join(f"{operator} {time}" for operator, time in system.operation_times.items())
        print(f"Час операцій — {times}")
        print_table(rows)
        print(f"Найменший час Tp — {rows[best_rows[0] - 1][3]}")
        print(f"Оптимальні форми — {', '.join(map(str, best_rows))}")
        print(f"Для направленого пошуку мінімуму достатньо {search_count} з {len(rows)} форм")


if __name__ == "__main__":
    main()
