import logging
from typing import Optional

logger = logging.getLogger(__name__)


def log_backend_not_loaded(
    backend: str, error: ImportError, package: Optional[str] = None
) -> None:
    """Log a backend that failed to load, as a warning unless ``package`` itself is missing.

    Args:
        backend: Backend name used in the log message.
        error: The error raised while importing the backend.
        package: Top-level package the backend wraps; None for a backend with no external package.
    """
    missing = getattr(error, "name", None)
    if package is not None and missing is not None and missing.split(".")[0] == package:
        logger.info(f"{backend} backend NOT loaded")
    else:
        logger.warning(f"{backend} backend NOT loaded: {error}")


try:
    import pandas as pd

    import visions.backends.pandas
    from visions.backends.pandas.test_utils import pandas_version

    if pandas_version[0] < 1:
        from visions.dtypes.boolean import BoolDtype
    logger.info(f"Pandas backend loaded {pd.__version__}")

except ImportError as e:
    log_backend_not_loaded("Pandas", e, "pandas")


try:
    import numpy as np

    import visions.backends.numpy

    logger.info(f"Numpy backend loaded {np.__version__}")
except ImportError as e:
    log_backend_not_loaded("Numpy", e, "numpy")


try:
    import pyspark

    import visions.backends.spark

    logger.info(f"Pyspark backend loaded {pyspark.__version__}")
except ImportError as e:
    log_backend_not_loaded("Pyspark", e, "pyspark")


try:
    import visions.backends.python

    logger.info("Python backend loaded")
except ImportError as e:
    log_backend_not_loaded("Python", e)
