"""Copy Qt's Danish base translations into the application bundle."""
from pathlib import Path
import shutil
from PySide6.QtCore import QLibraryInfo

source=Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath))/"qtbase_da.qm"
target=Path(__file__).resolve().parents[1]/"assets"/"qtbase_da.qm"
target.parent.mkdir(exist_ok=True)
if not source.is_file():
    raise FileNotFoundError(f"Qt Danish translations not found: {source}")
shutil.copyfile(source,target)
