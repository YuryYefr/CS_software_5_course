"""Еквівалентні форми арифметичного виразу за законом комутативності"""

import sys
from itertools import product

from lab_1 import ArithmeticAnalyzer
from lab_2 import TreeNode


class ExpressionReorderer:
    def __init__(self, tree: TreeNode):
        self.tree = tree

    def forms(self) -> list[str]:
        variants = {}
        pending = [(self.tree, False)]
        while pending:
            node, children_ready = pending.pop()
            if node in variants:
                continue
            if not children_ready:
                pending.append((node, True))
                pending.extend((child, False) for child in reversed(node.children))
                continue

            # Поєднуємо форми операндів і переставляємо їх для + та *
            forms = {}
            for children in product(*(variants[child].values() for child in node.children)):
                form = TreeNode(node.txt, *children)
                forms.setdefault(form.to_expression(), form)
                if node.txt in ("+", "*"):
                    swapped = TreeNode(node.txt, children[1], children[0])
                    forms.setdefault(swapped.to_expression(), swapped)
            variants[node] = forms
        return list(variants[self.tree])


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
        tree = TreeNode.from_tokens(analyzer.tokens)
        forms = ExpressionReorderer(tree).forms()
        for idx, expr in enumerate(forms, start=1):
            print(f"{idx}. {expr}")
