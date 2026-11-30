import re
from pathlib import Path

from rs_gov_scrapper.defaults import LOGDIR


def delete(item:Path,count:int)->int:
    name, ext = str(item).split(".")
    if (ext =="txt" or ext== "csv") and re.search("log", name):
        item.unlink()
        count+=1
    return count

def dir_process(file:Path,count:int)->int:
    print(f"{file} é uma pasta!")
    print("Iterando pelos filhos")
    for child in file.iterdir():
        if child.is_dir():
            count=dir_process(child,count)
        count=delete(child,count)
    print(f"Filhos de {file} concluídos")
    file.rmdir()
    return count

def clear_logs() -> None:
    count:int=0
    if LOGDIR.iterdir()
    print("Inciando exclusão dos logs")
    for file in LOGDIR.iterdir():
        if file.is_dir():
            count=dir_process(file,count)
            continue
        count=delete(file, count)

    print(f"{count} arquivos de log excluídos de {LOGDIR}")

if __name__ == "__main__":
    clear_logs()