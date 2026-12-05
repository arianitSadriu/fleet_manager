def is_empty(value):
    return not isinstance(value, str) or value.strip() == ""


def is_whole_number(value):
    # bool is a subclass of int in Python, so True/False must be rejected on purpose.
    return isinstance(value, int) and not isinstance(value, bool)


def is_positive(value):
    return is_whole_number(value) and value > 0


def is_non_negative(value):
    return is_whole_number(value) and value >= 0
