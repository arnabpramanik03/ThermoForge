"""Destination handling for report export; no security policy changes."""
import errno
import json
import logging
import os
import stat
import tempfile
from pathlib import Path

log = logging.getLogger(__name__)


class ExportDestinationError(OSError):
    """Failure specifically associated with the selected output location."""
    def __init__(self, path, stage, cause, missing_temp=False):
        self.path = Path(path)
        self.stage = stage
        self.original = cause
        win = getattr(cause, "winerror", None)
        code = getattr(cause, "errno", None)
        if win in (32, 33) or code == errno.EBUSY:
            reason = "The target or temporary file is in use. Close the document and try again."
        elif win in (39, 112) or code in (errno.ENOSPC, getattr(errno, "EDQUOT", -1)):
            reason = "The destination has insufficient space or exceeded its storage quota."
        elif isinstance(cause, PermissionError) or win == 5 or code in (errno.EACCES, errno.EPERM):
            reason = ("Access denied. Folder permissions or Windows Controlled Folder Access "
                      "may be responsible. Check Windows Security > Protection history "
                      "for a matching block. No security changes are required to choose another folder.")
        elif missing_temp:
            reason = ("The temporary report disappeared or was not created. A security policy, "
                      "storage problem, or another process may be involved. Check Protection history "
                      "for a matching block; this error alone does not prove Controlled Folder Access.")
        elif code == errno.EROFS or win == 19:
            reason = "The destination is read-only."
        elif isinstance(cause, FileNotFoundError) or win in (2, 3):
            reason = "The destination folder or file is no longer available."
        elif code in (errno.ENAMETOOLONG, errno.EINVAL, errno.EISDIR, errno.ENOTDIR) or win in (123, 206):
            reason = "The selected location or filename is invalid, too long, or is not a file."
        else:
            reason = "The selected output location could not be written or finalized."
        detail = f"{type(cause).__name__}: {cause}"
        super().__init__(f"{reason}\n\nLocation: {self.path}\nStage: {stage}\nDetails: {detail}")


def cleanup_temp(path):
    """Best effort cleanup must never mask the original export error."""
    try:
        Path(path).unlink(missing_ok=True)
    except OSError:
        log.warning("Could not remove temporary report file: %s", path, exc_info=True)


def create_checked_temp(path):
    """Check actual creation, writing and readback in the selected folder.

    Reuse the same file for export rather than relying on os.access or creating
    a second probe. A later permission change is still handled at replacement.
    """
    path = Path(path)
    name = None
    fd = None
    try:
        if not stat.S_ISDIR(path.parent.stat().st_mode):
            raise NotADirectoryError(errno.ENOTDIR, "Destination is not a folder", str(path.parent))
        if path.is_dir():
            raise IsADirectoryError(errno.EISDIR, "Destination is a directory", str(path))
        fd, name = tempfile.mkstemp(prefix=".thermoforge-", suffix=path.suffix, dir=path.parent)
        # A real write/flush catches errors not detectable with os.access.
        with os.fdopen(fd, "wb") as f:
            fd = None
            f.write(b"ThermoForge destination probe")
            f.flush()
            os.fsync(f.fileno())
        with open(name, "rb") as f:
            if f.read() != b"ThermoForge destination probe":
                raise OSError(errno.EIO, "Temporary file readback did not match", name)
        # Clear probe contents before handing the file to the renderer.
        with open(name, "wb"):
            pass
        return Path(name)
    except OSError as exc:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        if name is not None:
            cleanup_temp(name)
        raise ExportDestinationError(path, "Checking folder write access", exc,
                                     missing_temp=name is not None and isinstance(exc, FileNotFoundError)) from exc


def is_output_error(exc, temp):
    """Do not mislabel missing font/template or dependency errors as CFA."""
    for attr in ("filename", "filename2"):
        filename = getattr(exc, attr, None)
        if filename is not None:
            try:
                if os.path.normcase(os.path.abspath(os.fsdecode(filename))) == os.path.normcase(os.path.abspath(temp)):
                    return True
            except (TypeError, ValueError, OSError):
                pass
    return False


def settings_path():
    base = os.environ.get("LOCALAPPDATA")
    root = Path(base) / "ThermoForge" if base else Path.home() / ".thermoforge"
    return root / "report_export_settings.json"


def last_export_directory():
    try:
        value = json.loads(settings_path().read_text(encoding="utf-8"))
        folder = Path(value["last_successful_directory"])
        if folder.is_absolute() and folder.is_dir():
            return folder
    except (OSError, ValueError, KeyError, TypeError, RuntimeError):
        pass
    return None


def remember_export_directory(folder):
    """Only call after a successful export. Preference failure is nonfatal."""
    name = None
    try:
        path = settings_path()
        folder = Path(folder).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(prefix=".report-settings-", suffix=".json", dir=path.parent)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"last_successful_directory": str(folder)}, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
        return True
    except (OSError, ValueError, RuntimeError):
        log.warning("Report saved, but export location preference could not be saved", exc_info=True)
        return False
    finally:
        if name is not None:
            cleanup_temp(name)


def suggested_directory(downloads, exclude=None, use_last=True):
    """Only suggest a folder; never save to a different folder without consent."""
    candidates = [last_export_directory() if use_last else None,
                  Path(downloads) if downloads else None,
                  Path.home() / "Downloads", Path.home()]
    for folder in candidates:
        if folder is None:
            continue
        try:
            if folder.is_dir() and (exclude is None or folder.resolve() != Path(exclude).resolve()):
                return folder
        except (OSError, RuntimeError):
            continue
    return None
