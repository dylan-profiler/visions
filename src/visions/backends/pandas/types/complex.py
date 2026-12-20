import math
from typing import Union

import numpy as np
import pandas as pd
from pandas.api import types as pdt

from visions.backends.pandas import test_utils
from visions.backends.pandas.series_utils import series_not_empty
from visions.types.complex import Complex
from visions.types.string import String


def convert_val_to_complex(val: str) -> Union[complex, float]:
    result = complex(val)
    return (
        np.nan if any(math.isnan(val) for val in (result.real, result.imag)) else result
    )


def has_imaginary_marker(series: pd.Series) -> bool:
    """Report whether any value contains ``j`` or ``J``."""
    try:
        return bool(series.str.contains("j", case=False, regex=False, na=False).any())
    except (AttributeError, TypeError):
        return any("j" in v.lower() for v in series if isinstance(v, str))


def convert_to_complex_series(series: pd.Series) -> pd.Series:
    """Parse each value with ``complex()``; values with a NaN component become NaN.

    Raises:
        ValueError: A value is not a valid complex literal.
        TypeError: A value is not a string or number.
    """
    values = np.array(
        [convert_val_to_complex(v) for v in series.to_numpy(dtype=object)],
        dtype=complex,
    )
    return pd.Series(values, index=series.index, name=series.name)


@Complex.register_relationship(String, pd.Series)
def string_is_complex(series: pd.Series, state: dict) -> bool:
    if not has_imaginary_marker(series):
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
