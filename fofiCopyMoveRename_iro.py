from pathlib import Path
from terminalFormatting_iro import *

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

_ILLEGAL_NAMES = {
    "CON", "PRN", "AUX", "NUL",

    "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
    "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",

    "COM¹", "COM²", "COM³",
    "LPT¹", "LPT²", "LPT³",

    "CONIN$", "CONOUT$", "CLOCK$",
}

_CONVERT_FOFI_NAME = str.maketrans({
    **_ILLEGAL_CHARACTERS_PRINTABLES_ONLY_NNO_ALTERNATIVES,
    **{c: None for c in _ILLEGAL_CHARACTERS_NON_PRINTABLES_ONLY},
})

def _splitFofiNameAndSuffixes(fofiName:str) -> tuple[str, str]:
    p = Path(fofiName)
    suffixes = "".join(p.suffixes)
    stem = fofiName[:-len(suffixes)] if suffixes else fofiName
    return stem, suffixes

def convertToValidAndUniqueFofiName_returnsPath_cli(
    fofiParentPath: str | Path,
    fofiName: str,
    duplicateFofiPrefix: str = " (",
    duplicateFofiStartingIndex: int = 2,
    duplicateFofiSuffix: str = ")",
    illegalFofiPrefix: str = "",
    illegalFofiSuffix: str = "_",
    isLongPathEnabled: bool = False
) -> Path | None:
    fofiParentPath = Path(fofiParentPath)

    if not fofiParentPath.is_dir():
        return None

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
        while fofiPath.exists():
            fofiPath = fofiParentPath / f"{stem}{duplicateFofiPrefix}{nextIndex}{duplicateFofiSuffix}{suffixes}"
            nextIndex += 1

        if (len(fofiPath.name) > 255) or (not isLongPathEnabled and len(str(fofiPath)) > 259):
            xPrint(f"The final fofiName is too long: {fofiPath.name}", BOLD + RED)
            fofiName = xInput("Enter new fofiName (with extensions): ", BOLD + RED, BOLD + GREEN)
            continue

        return fofiPath
