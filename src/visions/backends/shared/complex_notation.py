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
