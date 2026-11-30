"""Лексичний і синтаксичний аналіз арифметичних виразів"""

import re
import sys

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
                    text = f"Некоректний запис числової константи {text!r}."
                elif text[0].isidentifier():
                    text = f"Некоректне ім’я змінної {text!r}."
                else:
                    text = f"Недопустима лексема {text!r}."
                errors_lst.append((symbol_position, text))
        tokens.append((kind, text, symbol_position))
    return tokens, errors_lst


def analyze(expression: str) -> list:
    tokens, errors_lst = tokenize(expression)
    if not tokens:
        return [(1, "Вираз порожній.")]

    state = "begin"
    openings = []
    symbol_position = 0
    txt = ""

    for kind, txt, symbol_position in tokens:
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
            if openings:
                openings.pop()
            elif state != "begin":
                errors_lst.append((symbol_position, "Закривальна дужка без пари."))
        state = next_state

    if state == "after_operator":
        errors_lst.append((symbol_position, f"Вираз не може закінчуватися оператором {txt!r}."))
    for opening in openings:
        errors_lst.append((opening, "Відкривальна дужка без пари."))
    return sorted(errors_lst, key=lambda error: error[0])


if __name__ == "__main__":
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
    for index, (position, message) in enumerate(errors, start=1):
        print(f"Помилка №{index}. Позиція {position} — {message}")
    print(f"Помилок - {err_count}" if err_count else "Помилок не виявлено.")
