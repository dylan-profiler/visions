import subprocess
import sys

import pytest

from visions.utils.images.image_utils import extract_exif, hash_image, open_image

# None in sys.modules makes `import x` raise ModuleNotFoundError, which is what a
# plain `pip install visions` looks like without the type_image_path extra.
HIDE_IMAGE_EXTRA = (
    "import sys; sys.modules['PIL'] = None; sys.modules['imagehash'] = None; "
)


def run_without_image_extra(code: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-c", HIDE_IMAGE_EXTRA + code],
        capture_output=True,
        text=True,
    )


def test_import_visions_without_image_extra():
    result = run_without_image_extra("import visions")
    assert result.returncode == 0, result.stderr


def test_image_helpers_name_the_missing_module_when_called():
    code = (
        "from visions.utils.images.image_utils import open_image; "
        "open_image('missing.png')"
    )
    result = run_without_image_extra(code)
    assert result.returncode != 0
    assert "PIL" in result.stderr


def test_image_helpers_work_with_image_extra(tmp_path):
    Image = pytest.importorskip("PIL.Image")
    path = tmp_path / "image.png"
    Image.new("RGB", (8, 8)).save(path)

    image = open_image(path)

    assert image.size == (8, 8)
    assert isinstance(hash_image(image), str)
    assert extract_exif(image) == {}


def run_with_hidden_modules(
    modules: list[str], code: str
) -> subprocess.CompletedProcess:
    hide = "".join(f"sys.modules[{m!r}] = None; " for m in modules)
    return subprocess.run(
        [sys.executable, "-c", f"import sys; {hide}{code}"],
        capture_output=True,
        text=True,
    )


def test_inference_without_geometry_extra():
    code = (
        "import pandas as pd; from visions import StandardSet; ts = StandardSet(); "
        "print(ts.infer_type(pd.Series(['a', 'b'])), "
        "ts.infer_type(pd.Series(['1.5', '2'])), ts.infer_type(['a', 'b']))"
    )
    result = run_with_hidden_modules(["shapely"], code)
    assert result.returncode == 0, result.stderr
    assert result.stdout.split() == ["String", "Float", "String"]


def test_missing_extras_log_no_backend_warning():
    result = run_with_hidden_modules(
        ["shapely", "PIL", "imagehash", "pyspark"], "import visions"
    )
    assert result.returncode == 0, result.stderr
    assert "backend NOT loaded" not in result.stderr


def test_broken_backend_logs_warning():
    result = run_with_hidden_modules(
        ["visions.backends.pandas.types.string"], "import visions"
    )
    assert result.returncode == 0, result.stderr
    assert "Pandas backend NOT loaded" in result.stderr
