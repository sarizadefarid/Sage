
import hashlib
import platform
import shutil
import urllib.request
import zipfile
from pathlib import Path

DENO_DIR = Path("/tmp/sage_bin")
DENO_PATH = DENO_DIR / "deno"

DENO_URL = (
    "https://github.com/denoland/deno/releases/download/"
    "v2.9.8/deno-x86_64-unknown-linux-gnu.zip"
)


def get_deno_path() -> str:
    # Lokal Windows mühitində mövcud Deno-dan istifadə et
    local_deno = shutil.which("deno")

    if local_deno:
        return local_deno

    # Vercel Linux mühiti üçün
    if platform.system() != "Linux":
        raise RuntimeError("Deno executable tapılmadı!")

    if DENO_PATH.exists():
        return str(DENO_PATH)

    DENO_DIR.mkdir(parents=True, exist_ok=True)

    archive_path = DENO_DIR / "deno.zip"
    checksum_url = DENO_URL + ".sha256sum"
    urllib.request.urlretrieve(DENO_URL, archive_path)
    try:
        with urllib.request.urlopen(checksum_url, timeout=20) as response:
            checksums = response.read().decode("utf-8")
        expected = checksums.strip().split()[0]
        digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        if digest != expected:
            raise RuntimeError("Deno arxivinin SHA-256 yoxlaması uğursuz oldu.")
    except Exception:
        archive_path.unlink(missing_ok=True)
        raise

    with zipfile.ZipFile(archive_path, "r") as archive:
        archive.extract("deno", DENO_DIR)

    archive_path.unlink(missing_ok=True)
    DENO_PATH.chmod(0o755)

    return str(DENO_PATH)
