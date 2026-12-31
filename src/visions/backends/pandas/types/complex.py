from typing import Union

import numpy as np
import pandas as pd
from pandas.api import types as pdt

from visions.backends.pandas import test_utils
from visions.backends.pandas.series_utils import series_not_empty
from visions.types.complex import Complex
from visions.types.string import String

HEAD_SIZE = 5
_I_SUFFIX_PREFIXES = ("nan", "inf", "infinity")


def imaginary_in_string(
    series: pd.Series, imaginary_indicator: tuple = ("j", "i")
) -> bool:
    """Report whether any value contains an imaginary indicator, ignoring case."""
    if isinstance(series.dtype, pd.StringDtype):
        return any(
            series.str.contains(v, case=False, regex=False, na=False).any()
            for v in imaginary_indicator
        )
    text = "".join(
        v for v in series.to_numpy(dtype=object) if isinstance(v, str)
    ).lower()
    return any(v in text for v in imaginary_indicator)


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


def convert_val_to_complex(val: str) -> Union[complex, float]:
    if isinstance(val, str):
        val = normalize_imaginary_suffix(val)
    result = complex(val)
    # NaN is the only value that is not equal to itself.
    if result.real != result.real or result.imag != result.imag:
        return np.nan
    return result


def convert_to_complex_series(series: pd.Series) -> pd.Series:
    """Parse each value as a complex number; values with a NaN component become NaN.

    Raises:
        ValueError: A value is not a valid complex literal.
        TypeError: A value is not a string or number.
    """
    parsed = np.array(
        [convert_val_to_complex(v) for v in series.to_numpy(dtype=object)],
        dtype=complex,
    )
    return pd.Series(parsed, index=series.index, name=series.name)


def head_parses_as_complex(series: pd.Series) -> bool:
    """Report whether the first ``HEAD_SIZE`` values all parse as complex numbers."""
    try:
        for v in series.iloc[:HEAD_SIZE].to_numpy(dtype=object):
            convert_val_to_complex(v)
    except (ValueError, TypeError, AttributeError):
        return False
    return True


@Complex.register_relationship(String, pd.Series)
def string_is_complex(series: pd.Series, state: dict) -> bool:
    if not head_parses_as_complex(series):
        return False

    if not imaginary_in_string(series):
        return False

    coerced_series = test_utils.option_coercion_evaluator(convert_to_complex_series)(
        series
    )

    return coerced_series is not None and bool(
        np.any(np.imag(coerced_series.to_numpy()) != 0)
    )


@Complex.register_transformer(String, pd.Series)
def string_to_complex(series: pd.Series, state: dict) -> pd.Series:
    return convert_to_complex_series(series)


@Complex.contains_op.register
@series_not_empty
def complex_contains(series: pd.Series, state: dict) -> bool:
    return pdt.is_complex_dtype(series)
