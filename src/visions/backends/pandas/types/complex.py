import math
import re
from typing import Union

import numpy as np
import pandas as pd
from pandas.api import types as pdt

from visions.backends.pandas import test_utils
from visions.backends.pandas.series_utils import series_not_empty
from visions.types.complex import Complex
from visions.types.string import String

_NUMERIC_I_SUFFIX = re.compile(r"([0-9.]|nan|inf|infinity)i(\s*\)?\s*)$", re.IGNORECASE)


def imaginary_in_string(
    series: pd.Series, imaginary_indicator: tuple = ("j", "i")
) -> bool:
    """Report whether any value contains an imaginary indicator, ignoring case."""
    try:
        return any(
            series.str.contains(v, case=False, regex=False, na=False).any()
            for v in imaginary_indicator
        )
    except (AttributeError, TypeError):
        return any(
            v in s.lower()
            for s in series
            if isinstance(s, str)
            for v in imaginary_indicator
        )


def normalize_imaginary_suffix(val: str) -> str:
    """Rewrite a trailing numeric ``i`` suffix to ``j``, so ``'2+3i'`` becomes ``'2+3j'``."""
    if val.rstrip(" )")[-1:] not in ("i", "I"):
        return val
    return _NUMERIC_I_SUFFIX.sub(r"\1j\2", val)


def convert_val_to_complex(val: str) -> Union[complex, float]:
    if isinstance(val, str):
        val = normalize_imaginary_suffix(val)
    result = complex(val)
    return (
        np.nan if any(math.isnan(val) for val in (result.real, result.imag)) else result
    )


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


@Complex.register_relationship(String, pd.Series)
def string_is_complex(series: pd.Series, state: dict) -> bool:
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
