import os
import shutil
from pathlib import Path
# iropy
from terminalFormatting_iro import *

# CHAPTER 1

_ILLEGAL_CHARACTERS_PRINTABLES_ONLY_NNO_ALTERNATIVES = {
    "?": "？",
    "<": "＜",
    ">": "＞",
    "*": "＊",
    '"': "”",
    ":": "：",
    "|": "｜",
    "/": "／",
    "\\": "＼",
}

_ILLEGAL_CHARACTERS_NON_PRINTABLES_ONLY = {
    "\x00", "\x01", "\x02", "\x03", "\x04", "\x05", "\x06", "\x07",
    "\x08", "\x09", "\x0a", "\x0b", "\x0c", "\x0d", "\x0e", "\x0f",
    "\x10", "\x11", "\x12", "\x13", "\x14", "\x15", "\x16", "\x17",
    "\x18", "\x19", "\x1a", "\x1b", "\x1c", "\x1d", "\x1e", "\x1f",
}

_CONVERT_FOFI_NAME = str.maketrans({
    **_ILLEGAL_CHARACTERS_PRINTABLES_ONLY_NNO_ALTERNATIVES,
    **{c: None for c in _ILLEGAL_CHARACTERS_NON_PRINTABLES_ONLY},
})

_ILLEGAL_NAMES = {
    "CON", "PRN", "AUX", "NUL",

    "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
    "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",

    "COM¹", "COM²", "COM³",
    "LPT¹", "LPT²", "LPT³",

    "CONIN$", "CONOUT$", "CLOCK$",
}

def _splitFofiNameAndSuffixes(fofiName: str) -> tuple[str, str]:
    p = Path(fofiName)
    suffixes = "".join(p.suffixes)
    stem = fofiName[:-len(suffixes)] if suffixes else fofiName
    return stem, suffixes

def _normalizePath(path: str | Path) -> str:
    return os.path.normcase(str(Path(path).resolve(strict=False)))

def _pathExistsUnlessIgnored(fofiPath: Path, ignoredPathNormalized: str | None) -> bool:
    if ignoredPathNormalized is not None and _normalizePath(fofiPath) == ignoredPathNormalized:
        return False
    return fofiPath.exists()

def convertToValidAndUniqueFofiName_returnsPath_cli(
    fofiParentPath: str | Path,
    fofiName: str,
    duplicateFofiPrefix: str = " (",
    duplicateFofiStartingIndex: int = 2,
    duplicateFofiSuffix: str = ")",
    illegalFofiPrefix: str = "",
    illegalFofiSuffix: str = "_",
    isLongPathEnabled: bool = False,
    ignorePath: str | Path | None = None,
) -> Path | None:
    fofiParentPath = Path(fofiParentPath)

    if not fofiParentPath.is_dir():
        return None

    ignoredPathNormalized = None
    if ignorePath is not None:
        ignoredPathNormalized = _normalizePath(ignorePath)

    while True:
        fofiName = fofiName.translate(_CONVERT_FOFI_NAME).lstrip(" ").rstrip(" .")

        if not fofiName:
            fofiName = "_"

        stem, suffixes = _splitFofiNameAndSuffixes(fofiName)
        if stem.upper() in _ILLEGAL_NAMES:
            stem = f"{illegalFofiPrefix}{stem}{illegalFofiSuffix}"
            fofiName = f"{stem}{suffixes}"
        fofiPath = fofiParentPath / fofiName

        nextIndex = duplicateFofiStartingIndex
        while _pathExistsUnlessIgnored(fofiPath, ignoredPathNormalized):
            fofiPath = fofiParentPath / f"{stem}{duplicateFofiPrefix}{nextIndex}{duplicateFofiSuffix}{suffixes}"
            nextIndex += 1

        fullPath = fofiPath.resolve(strict=False)
        if (len(fofiPath.name) > 255) or (not isLongPathEnabled and len(str(fullPath)) > 259):
            xPrint(f"The final fofiName is too long: {fofiPath.name}", BOLD + RED)
            fofiName = xInput("Enter new fofiName (without extensions): ", BOLD + RED, BOLD + GREEN)
            fofiName, _ = _splitFofiNameAndSuffixes(fofiName)
            fofiName = fofiName + suffixes
            continue

        return fofiPath

# CHAPTER 2

def _buildFinalPath(
    fofiParentPath: Path,
    fofiName: str,
    duplicateFofiPrefix: str,
    duplicateFofiStartingIndex: int,
    duplicateFofiSuffix: str,
    illegalFofiPrefix: str,
    illegalFofiSuffix: str,
    isLongPathEnabled: bool,
    ignorePath: str | Path | None = None,
) -> Path:
    return convertToValidAndUniqueFofiName_returnsPath_cli(
        fofiParentPath=fofiParentPath,
        fofiName=fofiName,
        duplicateFofiPrefix=duplicateFofiPrefix,
        duplicateFofiStartingIndex=duplicateFofiStartingIndex,
        duplicateFofiSuffix=duplicateFofiSuffix,
        illegalFofiPrefix=illegalFofiPrefix,
        illegalFofiSuffix=illegalFofiSuffix,
        isLongPathEnabled=isLongPathEnabled,
        ignorePath=ignorePath,
    )

def _samePath(path1: str | Path, path2: str | Path) -> bool:
    return _normalizePath(path1) == _normalizePath(path2)

def _printFailure(path: Path, e: Exception) -> None:
    xPrint(f"{path} failed due to exception: {e}", BOLD + RED)

def rename_cli(
    fofiParentPath: str | Path,
    initialName: str,
    finalName: str,
    duplicateFofiPrefix: str = " (",
    duplicateFofiStartingIndex: int = 2,
    duplicateFofiSuffix: str = ")",
    illegalFofiPrefix: str = "",
    illegalFofiSuffix: str = "_",
    isLongPathEnabled: bool = False,
) -> tuple[Path | None, str]:
    """
    Returns:
        (initialPath | finalPath, "Success")
        (None, "Source doesn't exist.")
        (None, "Failure due to some exception.")
    """
    fofiParentPath = Path(fofiParentPath)
    initialPath = fofiParentPath / initialName

    if not initialPath.exists():
        xPrint(f"{initialPath} doesn't exist.", RED + BOLD)
        return (None, "Source doesn't exist.")

    finalPath = _buildFinalPath(
        fofiParentPath=fofiParentPath,
        fofiName=finalName,
        duplicateFofiPrefix=duplicateFofiPrefix,
        duplicateFofiStartingIndex=duplicateFofiStartingIndex,
        duplicateFofiSuffix=duplicateFofiSuffix,
        illegalFofiPrefix=illegalFofiPrefix,
        illegalFofiSuffix=illegalFofiSuffix,
        isLongPathEnabled=isLongPathEnabled,
        ignorePath=initialPath,
    )

    if _samePath(initialPath, finalPath):
        return (initialPath, "Success")

    try:
        initialPath.rename(finalPath)
        return (finalPath, "Success")
    except Exception as e:
        _printFailure(initialPath, e)
        return (None, "Failure due to some exception.")

def move_cli(
    initialFofiParentPath: str | Path,
    initialName: str,
    finalFofiParentPath: str | Path,
    finalName: str,
    duplicateFofiPrefix: str = " (",
    duplicateFofiStartingIndex: int = 2,
    duplicateFofiSuffix: str = ")",
    illegalFofiPrefix: str = "",
    illegalFofiSuffix: str = "_",
    isLongPathEnabled: bool = False,
) -> tuple[Path | None, str]:
    """
    Returns:
        (finalPath, "Success")
        (None, "Source doesn't exist.")
        (None, "Destination's parent folder doesn't exist")
        (None, "Failure due to some exception.")
    """
    initialFofiParentPath = Path(initialFofiParentPath)
    finalFofiParentPath = Path(finalFofiParentPath)
    initialPath = initialFofiParentPath / initialName

    if not initialPath.exists():
        xPrint(f"{initialPath} doesn't exist.", RED + BOLD)
        return (None, "Source doesn't exist.")

    if not finalFofiParentPath.is_dir():
        return (None, "Destination's parent folder doesn't exist")

    finalPath = _buildFinalPath(
        fofiParentPath=finalFofiParentPath,
        fofiName=finalName,
        duplicateFofiPrefix=duplicateFofiPrefix,
        duplicateFofiStartingIndex=duplicateFofiStartingIndex,
        duplicateFofiSuffix=duplicateFofiSuffix,
        illegalFofiPrefix=illegalFofiPrefix,
        illegalFofiSuffix=illegalFofiSuffix,
        isLongPathEnabled=isLongPathEnabled,
        ignorePath=initialPath,
    )

    if _samePath(initialPath, finalPath):
        return (finalPath, "Success")

    try:
        shutil.move(initialPath, finalPath)
        return (finalPath, "Success")
    except Exception as e:
        _printFailure(initialPath, e)
        return (None, "Failure due to some exception.")

def copy_cli(
    initialFofiParentPath: str | Path,
    initialName: str,
    finalFofiParentPath: str | Path,
    finalName: str,
    duplicateFofiPrefix: str = " (",
    duplicateFofiStartingIndex: int = 2,
    duplicateFofiSuffix: str = ")",
    illegalFofiPrefix: str = "",
    illegalFofiSuffix: str = "_",
    isLongPathEnabled: bool = False,
) -> tuple[Path | None, str]:
    """
    Returns:
        (finalPath, "Success")
        (None, "Source doesn't exist.")
        (None, "Destination's parent folder doesn't exist")
        (None, "Failure due to some exception.")
    """
    initialFofiParentPath = Path(initialFofiParentPath)
    finalFofiParentPath = Path(finalFofiParentPath)
    initialPath = initialFofiParentPath / initialName

    if not initialPath.exists():
        xPrint(f"{initialPath} doesn't exist.", RED + BOLD)
        return (None, "Source doesn't exist.")

    if not finalFofiParentPath.is_dir():
        return (None, "Destination's parent folder doesn't exist")

    finalPath = _buildFinalPath(
        fofiParentPath=finalFofiParentPath,
        fofiName=finalName,
        duplicateFofiPrefix=duplicateFofiPrefix,
        duplicateFofiStartingIndex=duplicateFofiStartingIndex,
        duplicateFofiSuffix=duplicateFofiSuffix,
        illegalFofiPrefix=illegalFofiPrefix,
        illegalFofiSuffix=illegalFofiSuffix,
        isLongPathEnabled=isLongPathEnabled,
        ignorePath=None,
    )

    try:
        if initialPath.is_dir():
            shutil.copytree(initialPath, finalPath, symlinks=True) # symlinks are copied as symlinks only
        else:
            shutil.copy2(initialPath, finalPath)
        return (finalPath, "Success")
    except Exception as e:
        _printFailure(initialPath, e)
        return (None, "Failure due to some exception.")
