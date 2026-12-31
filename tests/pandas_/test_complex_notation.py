import numpy as np
import pandas as pd
import pytest

from visions.backends.pandas.types.complex import string_is_complex, string_to_complex
from visions.functional import infer_type
from visions.types import Complex
from visions.typesets import StandardSet


@pytest.mark.parametrize(
    "values,expected",
    [
        (["2+3i", "1-2i"], [2 + 3j, 1 - 2j]),
        (["3I", "4.5i"], [3j, 4.5j]),
        (["(1+2i)", "(3-4i)"], [1 + 2j, 3 - 4j]),
        (["1+2J"], [1 + 2j]),
        (["1+2J", "inf"], [1 + 2j, complex(np.inf, 0)]),
        (["1+2i", "NaN"], [1 + 2j, np.nan]),
        (["1+2j", "3-4i"], [1 + 2j, 3 - 4j]),
        (["(1+2i )", " 3-4i "], [1 + 2j, 3 - 4j]),
        (["1e3i", "-2.5e-1i"], [1000j, -0.25j]),
        (["1+infi", "2-nanI"], [complex(1, np.inf), np.nan]),
    ],
)
def test_complex_notation_is_complex(values, expected):
    series = pd.Series(values)

    assert string_is_complex(series, {})
    np.testing.assert_array_equal(
        string_to_complex(series, {}).to_numpy(), np.array(expected, dtype=complex)
    )
    assert infer_type(pd.DataFrame({"c": values}), StandardSet())["c"] == Complex


@pytest.mark.parametrize(
    "values",
    [
        ["inf", "Infinity"],
        ["1.5", "2"],
        ["hi", "pi"],
        ["i", "ii"],
        ["Hawaii", "taxi"],
    ],
)
def test_non_complex_strings_are_not_complex(values):
    assert not string_is_complex(pd.Series(values), {})
