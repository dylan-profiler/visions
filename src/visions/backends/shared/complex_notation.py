from collections.abc import Iterable

_I_SUFFIX_PREFIXES = ("nan", "inf", "infinity")


def normalize_imaginary_suffix(val: str) -> str:
    """Rewrite a trailing numeric ``i`` suffix to ``j``, so ``'2+3i'`` becomes ``'2+3j'``."""
    end = len(val.rstrip())
    if val[end - 1 : end] == ")":
        end = len(val[: end - 1].rstrip())
    if end < 2 or val[end - 1] not in "iI":
        return val
    before = val[: end - 1]
    if before[-1] in "0123456789." or before.lower().endswith(_I_SUFFIX_PREFIXES):
        return before + "j" + val[end:]
    return val


def to_complex(val) -> complex:
    """Parse ``val`` with ``complex()``, also accepting a trailing numeric ``i`` suffix.

    Raises:
        ValueError: ``val`` is not a valid complex literal.
        TypeError: ``val`` is not a string or number.
    """
    return complex(normalize_imaginary_suffix(val) if isinstance(val, str) else val)


def parse_complex_values(values: Iterable) -> list[complex]:
    """Parse each value with ``complex()``, switching to ``to_complex`` from the first value only it accepts.

    Raises:
        ValueError: A value is not a valid complex literal.
        TypeError: A value is not a string or number.
    """
    parsed = []
    parse = complex
    for v in values:
        try:
            parsed.append(parse(v))
        except ValueError:
            if parse is to_complex:
                raise
            parse = to_complex
            parsed.append(parse(v))
    return parsed
