"""Еквівалентні форми арифметичного виразу шляхом розкриття дужок"""

import sys

from lab_1 import ArithmeticAnalyzer
from lab_2 import TreeNode
from lab_2.tree import PRIORITY


class ExpressionExpander:
    def __init__(self, tree: TreeNode):
        self.tree = tree

    def forms(self) -> list[str]:
        tree = self.tree
        forms = []
        seen = set()
        while True:
            math_expression = self._format(tree)
            if math_expression not in seen:
                forms.append(math_expression)
                seen.add(math_expression)
            expanded = self._expand_once(tree)
            if expanded is tree:
                return forms
            tree = expanded

    @classmethod
    def _expand_once(cls, tree: TreeNode) -> TreeNode:
        # Спочатку переглядаємо внутрішні піддерева
        pending = [(tree, 0)]
        while pending:
            node, idx = pending[-1]
            if idx < len(node.children):
                pending[-1] = (node, idx + 1)
                pending.append((node.children[idx], 0))
                continue

            pending.pop()
            expanded = cls._expand_node(node)
            if expanded is not node:
                for parent, idx in reversed(pending):
                    children = list(parent.children)
                    children[idx - 1] = expanded
                    expanded = TreeNode(parent.txt, *children)
                return expanded
        return tree

    @staticmethod
    def _expand_node(node: TreeNode) -> TreeNode:
        if not node.children:
            return node
        if len(node.children) == 1:
            child = node.children[0]
            if child.txt == "-" and len(child.children) == 1:
                return child.children[0]
            if len(child.children) == 2:
                left, right = child.children
                operator = {"+": "-", "-": "+"}.get(child.txt, child.txt)
                return TreeNode(operator, TreeNode("-", left), right)
            return node

        left, right = node.children
        if node.txt in "+-" and right.txt == "-" and len(right.children) == 1:
            operator = "-" if node.txt == "+" else "+"
            return TreeNode(operator, left, right.children[0])

        left_sum = left.txt in "+-" and len(left.children) == 2
        right_sum = right.txt in "+-" and len(right.children) == 2
        if node.txt == "-" and right_sum:
            first, second = right.children
            operator = "-" if right.txt == "+" else "+"
            return TreeNode(operator, TreeNode("-", left, first), second)

        # Збираємо послідовні ділення в один знаменник
        if node.txt == "/" and left.txt == "/":
            numerator, denominator = left.children
            return TreeNode("/", numerator, TreeNode("*", denominator, right))

        if node.txt in "*/" and left_sum:
            first, second = left.children
            return TreeNode(
                left.txt, TreeNode(node.txt, first, right), TreeNode(node.txt, second, right)
            )
        if node.txt == "*" and right_sum:
            first, second = right.children
            return TreeNode(right.txt, TreeNode("*", left, first), TreeNode("*", left, second))
        return node

    @staticmethod
    def _format(tree: TreeNode) -> str:
        parts = []
        pending = [(tree, 0, True)]
        while pending:
            item = pending.pop()
            if isinstance(item, str):
                parts.append(item)
                continue

            node, min_priority, allow_sign = item
            if not node.children:
                parts.append(node.txt)
                continue

            unary = len(node.children) == 1
            priority = PRIORITY["u-" if unary else node.txt]
            if priority < min_priority or (unary and not allow_sign):
                parts.append("(")
                pending.append(")")
                allow_sign = True

            if unary:
                parts.append("-")
                pending.append((node.children[0], priority + 1, False))
            else:
                left, right = node.children
                right_priority = priority + (node.txt in "-/")
                pending.append((right, right_priority, False))
                pending.append(f" {node.txt} ")
                pending.append((left, priority, allow_sign))
        return "".join(parts)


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
        forms = ExpressionExpander(tree).forms()
        if "".join(math_expression.split()) != "".join(forms[0].split()):
            forms.insert(0, math_expression.strip())
        for idx, expr in enumerate(forms, start=1):
            print(f"{idx}. {expr}")
