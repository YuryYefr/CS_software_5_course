"""Побудова дерева паралельної форми арифметичного виразу"""

import sys

from helpers import print_errors
from lab_1 import ArithmeticAnalyzer
from .tree import TreeNode


def main() -> None:
    math_expression = " ".join(sys.argv[1:])
    if len(sys.argv) == 1:
        try:
            math_expression = input("Введіть арифметичний вираз: ")
        except EOFError:
            math_expression = ""

    analyzer = ArithmeticAnalyzer(math_expression)
    errors = analyzer.analyze()
    if errors:
        print_errors(errors)
    else:
        tree = TreeNode.from_tokens(analyzer.tokens).parallel_tree()
        levels = tree.build_levels()
        tree.print_tree(levels)
        for number, level in enumerate(levels, start=1):
            operators = " ".join(node.txt for node in level)
            print(f"Ярус {number} ({len(level)}) — {operators}")
        print(f"Ширина — {max(map(len, levels), default=0)}")
        print(f"Кількість ярусів — {len(levels)}")


if __name__ == "__main__":
    main()
