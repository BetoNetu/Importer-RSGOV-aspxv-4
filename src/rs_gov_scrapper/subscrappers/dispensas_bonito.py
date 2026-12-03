"""Implementação do Portal de Dispensas e Inexigibilidades de Chamamento Público entre 2020 e 2024
do Governo do RS(apelidado no código de "Portal Bonito")"""
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from time import sleep
from zoneinfo import ZoneInfo

# Marcações de tipo e pequenos elementos customizados
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from rs_gov_scrapper.defaults import (
    LOGDIR,
    OUTPATH,
    print_and_log,
    sel_errors_and_others,
)

bonito_log_dir=LOGDIR/"errors-dispenss-portal-bonito"
bonito_log_dir.mkdir(parents=True,exist_ok=True)
timestamp=datetime.now(ZoneInfo('America/Sao_Paulo')).strftime("%H_%M_%S-%d_%m_%Y")
error_log_file=bonito_log_dir/f"bonito-error-log-{timestamp}.csv"

def logger(url,link,pdf_url) -> None:
    if not error_log_file.exists():
        with open(error_log_file,"x")as x:
            x.write('"timestamp";"url_pagina";"link_entrada";"pdf_link"\n')
   
    log_stamp=datetime.now(ZoneInfo('America/Sao_Paulo')).strftime("%H:%M:%S-%d/%m/%Y")
    with open(error_log_file,"a")as a:
        log_url=f"{url if isinstance(url,str) else "None"}"
        log_link_entrada=f"{link if isinstance(link,str) else "None"}"
        log_pdf_link=f"{pdf_url if isinstance(pdf_url,str) else "None"}"
        a.write(f"\"{log_stamp}\";\"{log_url}\";\"{log_link_entrada}\";\"{log_pdf_link}\"\n") 

def sel(driver:WebDriver,wait:WebDriverWait, url:str)->tuple[bool,list[str]|None]:
    """Lógica do Selenium para o Portal Bonito"""
    success=False
    driver.get(url)
    #Entradas
    try:
        #driver.get(url)
        wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR,'h2.conteudo-lista__item__titulo a')))
        # Your link filtering logic
        links = []
        print_and_log('filtrando hrefs')
        h2=driver.find_elements(By.CSS_SELECTOR,'h2.conteudo-lista__item__titulo a')
        for each in h2:
            link=each.get_attribute("href")
            if link is None:
                logger(url,None,None)
                continue
            print_and_log(f"Achado {link}")
            links.append(link)
    #PDFs
        print_and_log("Buscando PDFs nas entradas")
        texts:list=[]
        errors=[]
        for link in links:
            print_and_log(f"Buscando pdf em {link}")
            driver.get(link)
            try:
                text_el=driver.find_element(By.CSS_SELECTOR, 'div.artigo__texto p a')
                pdf_url=text_el.get_attribute("href")
                check= pdf_url.endswith(".pdf") if isinstance(pdf_url, str) else False
            except sel_errors_and_others as e:
                print_and_log(e)
                print_and_log(f"Sem URL para PDF localizada em {link}")
                logger(url,link,None)
                errors.append(link)
                continue
            if check is not True:
                print_and_log(f"{pdf_url} Não é um PDF. Indo para o próximo")
                logger(url,link,pdf_url)
                errors.append(link)
                continue
            print_and_log(f"PDF localizado: {pdf_url}")
            texts.append(f"{pdf_url if isinstance(pdf_url,str) else "None"}")
        # Errors é para links/entradas que não possuem link de PDF
        # Ou que seu elemento foi equivocadamente configurado
        if len(errors)>0:
            print_and_log(f"Erros ocorreram, por favor cheque o {error_log_file} (tablea com os links que deram errado)")
        success=True
        return success, texts
    except sel_errors_and_others as e:
        print_and_log(f"Ocorreu um erro: {e}")
        return success, None

def curl(url:str,out_dir:Path)->bool:
    curl_cmd="curl"
    
    if sys.platform == 'win32' or sys.platform=='cygwin':
        curl_cmd="curl.exe" # 'curl' no Windows 
    
    # Curl quase sempre vem instalado
    print_and_log(f"Baixando arquivo via curl (https://curl.se) de {url}")
    cmd: list[str] = [
        f"{curl_cmd}", "-vSL",
        "--max-time", "30",
        "--compressed",
        "-A", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "--output-dir", f"{out_dir}",
        "-O", f"{url}"
    ]
    r: subprocess.CompletedProcess[str] = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if r.returncode != 0:
        print (RuntimeError(f"curl falhou para {url}: ({r.returncode}): {r.stderr.strip()}"))
        logger(None,None,url)
        return False
    print_and_log(f"Arquivo salvo em {out_dir}")
    return True

def dispensas_bonito(mod:bool=False,driver:WebDriver|None=None,wait:WebDriverWait|None=None) -> tuple[bool,str|None,str|None]:
    """
    dispensas_bonito
    ---
    
    ## Description

    Lida com a importação do "Portal Bonito"
    Vai até cada página e busca o PDF relativo a cada entrada ali localizada.
    
    ---

    Args:

    mod:bool
    Deafult=False

    driver:WebDriver|None
    Deafult=None
    
    wait:WebDriverWait|None
    Deafult=None

    **Nota**: 
    `mod` é um `bool` de teste que limita a função a uma página ao executar este arquivo em si,
    não interfere no processamento. Além disso `driver` e `wait` são `None` por padrão pois são informados
    pela classe do Scrapper, tendo valores adicionados apenas quando `mod is True`

    ---

    ## Outputs:

    Interaction Sucess:bool
    "Portal de Dispensas e Ineligbilidades(Bonito)"|None
    bonito_out:str|None

    ---

    """
    pages=range(1,24+1) #Hardcoded pois ele tem essas páginas e finaliza
    if mod is True or driver is None or wait is None:
        pages=[1]
        options = webdriver.FirefoxOptions()
        driver = webdriver.Firefox(options=options)
        wait: WebDriverWait = WebDriverWait(driver, 30)
    for p in pages:
        url=f"https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades?palavraschave=&publicacaodatahoraini=&publicacaodatahorafim=&ordem=ANTIGAS&pagina={p}"
        sel_success, pdf_list= sel(driver,wait,url)
    # Download
        if sel_success is True and  pdf_list is not None and len(pdf_list) > 0:
            bonito_out=OUTPATH/"bonito-out"
            bonito_out.mkdir(exist_ok=True,parents=True)
            for pdf in pdf_list:
                download_status=curl(pdf,bonito_out)
                if download_status is not True:
                    print_and_log(f"Erro ao baixar arquivo de {pdf}")
                    print_and_log(f"Veja {error_log_file} para mais detalhes")
                    continue # Próximo
                print_and_log(f"Baixou-se {pdf} em {bonito_out}")
        for idx in range(3):
            print(f"\rAguardando:{3-(idx+1):3d}",end="",flush=True); 
            sleep(1)
        print()
        print_and_log(f"Indo para a próxima página {p+1}")
    return True, "Portal de Dispensas e Ineligbilidades(Bonito)", str(bonito_out)

if __name__ == "__main__":
    print(dispensas_bonito(True))
