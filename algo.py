import os, yaml
import platform
from pathlib import Path

sort_path = None

# Getting the folder to be sorted
def update():
    global sort_path
    SETTINGS_FILE = "settings.yaml"
    with open(SETTINGS_FILE, "r") as f:
        settings = yaml.safe_load(f)
        BASE_PATH = settings["paths"]["sort_folder"]
        sort_path = os.path.join(BASE_PATH, SORT_DIR)

# Variables for easier use
platfrm = platform.system()
BASE_DIR = Path(__file__).resolve().parent

SORT_DIR = "sort"
SUBFOLDERS = {
    "docs": ["doc", "docx", "pdf", "odt", "rtf"],
    "spreadsheets": ["xls", "xlsx", "csv"],
    "presentations": ["ppt", "pptx"],
    "text": ["txt", "md"],
    "images": ["jpg", "jpeg", "png", "gif", "svg", "webp"],
    "audio": ["mp3", "wav", "flac", "aac", "ogg"],
    "video": ["mp4", "mov", "avi", "mkv", "webm"],
    "archives": ["zip", "rar", "7z", "tar", "gz"],
    "code": ["py", "js", "ts", "html", "css", "json", "yaml", "yml"]
}

def find_ext(file): #Finding the extension using this
    spl = file.split(".")
    ext = spl[len(spl)-1:][0]
    return ext

def sort_files(files): #Sorting files using this
    file_types = {}
    for i in SUBFOLDERS.keys():
        file_types[i] = []
    for file in files:
        ext = find_ext(file)
        for i in SUBFOLDERS.keys():
            if ext in SUBFOLDERS[i] and not sort_path in file and not str(BASE_DIR) in file:
                file_types[i].append(file)
    return file_types

def move_files(files, folder): #Moving files to the sort/ folder in the designated areas
    for i in files.keys():
        for j in files[i]:
            subfolder = os.path.join(sort_path, i)
            if platfrm == "Windows":
                name = j.split("\ ")
                name = list(filter(None, name))
                name = name[len(name)-1]
            else:
                name = j.split("/")
                name = list(filter(None, name))
                name = name[len(name)-1]
            pth = os.path.join(subfolder, name)
            os.rename(j, pth)

def sort(): #This is what the app uses to acutally sort the files
    global sort_path
    os.makedirs(sort_path, exist_ok=True)
    for folder in SUBFOLDERS.keys():
        os.makedirs(os.path.join(sort_path, folder), exist_ok=True)

    for root, dirs, files in os.walk(BASE_PATH):
        dirs[:] = [d for d in dirs if d != SORT_DIR]
        f = []
        for file in files:
            f.append(os.path.join(root, file))
        ft = sort_files(f)
        move_files(ft, SUBFOLDERS)
