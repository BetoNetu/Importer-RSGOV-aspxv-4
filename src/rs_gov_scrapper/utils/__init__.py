import re
from collections.abc import Generator
from pathlib import Path

from rs_gov_scrapper.defaults import LOGDIR


def _delete(item:Path,count:int)->int:
    """
    _delete
    ---

    ## Description:

    Exclui os arquivos

    ---

    Args:

    file:pathlib.Path

    count:int

    ---
    ## Outputs

    count:int

    ---

    ## Declaration
    ```python
    def _delete(item:Path,count:int)->int:
    ```
    """
    name, ext = str(item).split(".")
    if (ext =="txt" or ext== "csv") and re.search("log", name):
        item.unlink()
        count+=1
    return count

def _dir_process(file:Path,count:int)->int:
    """
    # _dir_process
    ---

    ## Description:

    Função responsável por "caminhar" pelos diretórios de modo recursivo

    ---

    Args:

    file:pathlib.Path

    count:int

    ---
    ## Outputs

    count:int
    
    ---

    ## Declaration
    ```python
    def _dir_process(item:Path,count:int)->int:
    ```
    """
    print(f"{file} é uma pasta!")
    print("Iterando pelos filhos")
    for child in file.iterdir():
        if child.is_dir():
            count=_dir_process(child,count)
        count=_delete(child,count)
    print(f"Filhos de {file} concluídos")
    file.rmdir()
    return count

def clear_logs() -> None:
    """
    # clear_logs
    ---

    ## Description

    Limpa os arquivos csv e txt de logs.
    
    ---

    Args:

    _:None

    ---
    
    ## Outputs:

    _:None
    
    ---
    """
    _count:int=0
    print("Inciando exclusão dos logs")
    files: Generator[Path, None, None]=LOGDIR.iterdir()
    for file in files:
        if file.is_dir():
            _count=_dir_process(file,_count)
            continue
        _count=_delete(file, _count)
    if _count > 0:
        print(f"{_count} arquivos de log excluídos de {LOGDIR}")
    else:
        print("Nenhum arquivo de log detectado para ser excluído")
if __name__ == "__main__":
    clear_logs()