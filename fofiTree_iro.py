# To AI: Do not remove any \n.

import os
from pathlib import Path
from typing import Iterator
# pip
from natsort import os_sort_keygen
# iropy
from terminalFormatting_iro import *

_FILE_EXPLORER_KEY = os_sort_keygen()
_ERROR_TEXT = {
    1: "<Permission Error>",
    2: "<File Not Found Error>",
    3: "<An Unlisted Error Occurred>",
}

def _sortFofis(
    pathToSort: str,
) -> tuple[list[os.DirEntry], int, int]:
    folders: list[os.DirEntry] = []
    files: list[os.DirEntry] = []

    try:
        with os.scandir(pathToSort) as iterator:
            foldersAppend = folders.append
            filesAppend = files.append

            for item in iterator:
                if item.is_dir(follow_symlinks=False):
                    foldersAppend(item)
                else:
                    filesAppend(item)
    except PermissionError:
        return [], 0, 1
    except FileNotFoundError:
        return [], 0, 2
    except OSError:
        return [], 0, 3

    explorerKey = _FILE_EXPLORER_KEY
    folders.sort(key=lambda item: explorerKey(item.name))
    files.sort(key=lambda item: explorerKey(item.name))

    folderCount = len(folders)
    folders.extend(files)
    return folders, folderCount, 0

def _walkTree(
    pathToScan: str,
    prefix: str,
) -> Iterator[str]:
    items, folderCount, errorCode = _sortFofis(pathToScan)

    if errorCode:
        yield prefix + "└── " + _ERROR_TEXT[errorCode]
        return
    if not items:
        yield prefix + "└── <Empty Folder>"
        return

    lastIndex = len(items) - 1
    for index, item in enumerate(items):
        isLast = (index == lastIndex)
        branch = "└── " if isLast else "├── "
        childNnoPrefix = prefix + ("    " if isLast else "│   ")

        yield prefix + branch + item.name
        if index < folderCount:
            yield from _walkTree(item.path, childNnoPrefix)

def writeFofiTreeToTextFile(
    pathToScan: str,
    outputTextFileNnoPath: str,
) -> bool:
    pathToScan_pathObj = Path(pathToScan).expanduser()
    outputPath = Path(outputTextFileNnoPath).expanduser()
    pathToScan_string = os.path.abspath(os.fspath(pathToScan_pathObj))

    if not pathToScan_pathObj.is_dir():
        xPrint(f"{pathToScan_pathObj} doesn't exist, or is not a folder.\n", BOLD + RED)
        return False
    if not outputPath.parent.is_dir():
        xPrint(f"{outputPath.parent} doesn't exist, or is not a folder.\n", BOLD + RED)
        return False

    rootFolderNnoLine = pathToScan_pathObj.name or str(pathToScan_pathObj)
    try:
        with outputPath.open("w", encoding="utf-8", newline="\n") as file:
            write = file.write
            write(rootFolderNnoLine)

            for line in _walkTree(pathToScan_string, ""):
                write("\n")
                write(line)
    except OSError as e:
        xPrint(f"Failed to write to {outputPath}: {e}\n", BOLD + RED)
        return False
    return True
