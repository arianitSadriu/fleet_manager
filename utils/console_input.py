from exceptions.fleet_exceptions import InvalidInputError


def ask_text(prompt):
    text = input(prompt).strip()

    if not text:
        raise InvalidInputError("Input cannot be empty.")

    return text


def parse_int(text):
    try:
        return int(text)
    except ValueError:
        raise InvalidInputError(f"'{text}' is not a whole number.")


def ask_int(prompt):
    return parse_int(input(prompt).strip())


def ask_optional_int(prompt):
    # Returns None when the user just presses Enter.
    text = input(prompt).strip()

    if not text:
        return None

    return parse_int(text)


def ask_yes_no(prompt):
    answer = input(prompt + " (y/n): ").strip().lower()
    return answer in ("y", "yes")
