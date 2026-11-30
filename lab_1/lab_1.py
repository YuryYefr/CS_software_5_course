"""Лексичний і синтаксичний аналіз арифметичних виразів"""

import re
import sys
from pathlib import Path

# Для кожної лексеми вказано допустимі початкові стани й стан переходу
OPERAND_STATES = {"begin", "after_open", "after_operator"}
SIGN_STATES = {"begin", "after_open", "after_operand"}
TRANSITIONS = {
    "operand": (OPERAND_STATES, "after_operand"),
    "(": (OPERAND_STATES, "after_open"),
    ")": ({"after_operand"}, "after_operand"),
    "+": (SIGN_STATES, "after_operator"),
    "-": (SIGN_STATES, "after_operator"),
    "*": ({"after_operand"}, "after_operator"),
    "/": ({"after_operand"}, "after_operator"),
}


class ArithmeticAnalyzer:
    def __init__(self, expression: str):
        self.tokens, self.lexical_errors = self.tokenize(expression)

    @staticmethod
    def tokenize(expression: str) -> tuple[list, list]:
        tokens = []
        errors_lst = []
        for match in re.finditer(r"[+*/()-]|[^\s+*/()-]+", expression):
            text = match.group()
            symbol_position = match.start() + 1
            kind = text if text in "+-*/()" else "operand"  # операнд чи оператор
            if kind == "operand":
                is_number = re.fullmatch(r"[0-9]+(?:\.[0-9]*)?|\.[0-9]+", text)
                if not is_number and not text.isidentifier():
                    if text[0].isdecimal() or text[0] == ".":
                        error_msg = f"Некоректний запис числової константи {text!r}."
                    elif text[0].isidentifier():
                        error_msg = f"Некоректне ім’я змінної {text!r}."
                    else:
                        error_msg = f"Недопустима лексема {text!r}."
                    errors_lst.append((symbol_position, error_msg))
            tokens.append((kind, text, symbol_position))
        return tokens, errors_lst

    def analyze(self) -> list:
        if not self.tokens:
            return [(1, "Вираз порожній.")]

        errors_lst = self.lexical_errors.copy()
        state = "begin"
        openings = []
        last_position = 0
        last_txt = ""

        for idx, (kind, txt, symbol_position) in enumerate(self.tokens):
            if kind == ")" and not openings:
                if idx == 0:
                    result_message = f"Вираз не може починатися з {txt!r}."
                else:
                    result_message = "Закривальна дужка без пари."
                errors_lst.append((symbol_position, result_message))
                continue

            allowed_states, next_state = TRANSITIONS[kind]
            if state not in allowed_states:
                if state == "begin":
                    result_message = f"Вираз не може починатися з {txt!r}."
                elif state == "after_operand":
                    result_message = f"Перед {txt!r} пропущено оператор."
                elif state == "after_open":
                    if kind == ")":
                        result_message = "Порожні дужки."
                    else:
                        result_message = f"Оператор {txt!r} недопустимий одразу після '('."
                elif kind == ")":
                    result_message = "Перед ')' пропущено операнд після оператора."
                else:
                    result_message = f"Два оператори поспіль. Перед {txt!r} пропущено операнд."
                errors_lst.append((symbol_position, result_message))

            if kind == "(":
                openings.append(symbol_position)
            elif kind == ")":
                openings.pop()
            state = next_state
            last_position, last_txt = symbol_position, txt

        if state == "after_operator":
            if last_position == self.tokens[-1][2]:
                result_message = f"Вираз не може закінчуватися оператором {last_txt!r}."
            else:
                result_message = f"Після оператора {last_txt!r} пропущено операнд."
            errors_lst.append((last_position, result_message))
        for opening in openings:
            errors_lst.append((opening, "Відкривальна дужка без пари."))
        return sorted(errors_lst, key=lambda error: error[0])


def tokenize(expression: str) -> tuple[list, list]:
    return ArithmeticAnalyzer.tokenize(expression)


def analyze(expression: str) -> list:
    return ArithmeticAnalyzer(expression).analyze()


def main() -> None:
    if not __package__:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from helpers import print_errors

    math_expression = " ".join(sys.argv[1:])
    print(math_expression)
    if len(sys.argv) == 1:
        prompt = "Введіть арифметичний вираз: "
        try:
            math_expression = input(prompt)
        except EOFError:
            math_expression = ""

    errors = analyze(math_expression)
    err_count = len(errors)
    print_errors(errors)
    print(f"Помилок - {err_count}" if err_count else "Помилок не виявлено.")


if __name__ == "__main__":
    main()
