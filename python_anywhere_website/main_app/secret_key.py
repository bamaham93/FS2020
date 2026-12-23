import os
import secrets
from pathlib import Path


def load_or_create_secret_key(path):
    """
    Read this machine's secret key, creating it the first time.

    The file is private to the machine and never committed. Deleting it makes a
    new key, which signs everyone out.
    """
    path = Path(path)
    if not path.exists():
        # Written aside and linked into place, so two processes starting at once
        # end up with the same complete key.
        draft = path.with_name(f"{path.name}.{os.getpid()}.{secrets.token_hex(4)}")
        descriptor = os.open(draft, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w") as file:
            file.write(secrets.token_urlsafe(50))
        try:
            os.link(draft, path)
        except FileExistsError:
            pass
        finally:
            draft.unlink()
    key = path.read_text().strip()
    if not key:
        raise RuntimeError(f"{path} is empty. Delete it to create a new key.")
    return key
