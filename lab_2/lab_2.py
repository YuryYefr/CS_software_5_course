"""Побудова дерева паралельної форми арифметичного виразу"""

import sys

from lab_1 import ArithmeticAnalyzer
from .tree import TreeNode


if __name__ == "__main__":
    math_expression = " ".join(sys.argv[1:])
    if len(sys.argv) == 1:
        try:
            math_expression = input("Введіть арифметичний вираз: ")
        except EOFError:
            math_expression = ""

    analyzer = ArithmeticAnalyzer(math_expression)
    errors = analyzer.analyze()
    if errors:
        for idx, (position, txt) in enumerate(errors, start=1):
            print(f"Помилка №{idx}. Позиція {position} — {txt}")
    else:
        tree = TreeNode.from_tokens(analyzer.tokens).parallel_tree()
        levels = tree.build_levels()
        tree.print_tree(levels)
        for number, level in enumerate(levels, start=1):
            operators = " ".join(node.txt for node in level)
            print(f"Ярус {number} ({len(level)}) — {operators}")
        print(f"Ширина — {max(map(len, levels), default=0)}")
        print(f"Кількість ярусів — {len(levels)}")
