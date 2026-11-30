"""Itens exportáveis para mútliplos arquivos. Ajuda a evitar """
from datetime import datetime
from pathlib import Path
from textwrap import dedent
from typing import Any
from zoneinfo import ZoneInfo

import selenium.webdriver.remote.errorhandler as sel_error

ROOT:Path=Path(__file__).parent.parent.parent
OUTPATH=ROOT/"download"
LOGDIR=ROOT/"log"
timestamp=datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H_%M_%S-%d_%m_%Y")
LOGFILE=LOGDIR/f"log_RsGovScrapper_{timestamp}.txt"
URLS:dict[str,str]={
    "Parcerias": "https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ParceriaFirmada-PESQUISAR_OUT.aspx",
    "Convênios": "https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ConvenioFirmado-PESQUISAR_OUT.aspx",
    "Dispensas-Bonito":"https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades",
    "Chamamentos": "https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalEditalConvenio-PESQUISAR_OUT.aspx"
}   
sel_errors_and_others:tuple=(
        #Selenium Exceptions
        sel_error.DetachedShadowRootException,
        sel_error.ElementClickInterceptedException,
        sel_error.ElementNotInteractableException,
        sel_error.ElementNotSelectableException,
        sel_error.ElementNotVisibleException,
        sel_error.ImeActivationFailedException,
        sel_error.ImeNotAvailableException,
        sel_error.InsecureCertificateException,
        sel_error.InvalidArgumentException,
        sel_error.InvalidCookieDomainException,
        sel_error.InvalidCoordinatesException,
        sel_error.InvalidElementStateException,
        sel_error.InvalidSelectorException,
        sel_error.InvalidArgumentException,
        sel_error.JavascriptException,
        sel_error.MoveTargetOutOfBoundsException,
        sel_error.NoAlertPresentException,
        sel_error.NoSuchCookieException,
        sel_error.NoSuchElementException,
        sel_error.NoSuchFrameException,
        sel_error.NoSuchShadowRootException,
        sel_error.NoSuchWindowException,
        sel_error.ScreenshotException,
        sel_error.SessionNotCreatedException,
        sel_error.StaleElementReferenceException,
        sel_error.TimeoutException,
        sel_error.UnableToSetCookieException,
        sel_error.UnexpectedAlertPresentException,
        sel_error.UnknownMethodException,
        sel_error.WebDriverException,
        #stdlib Exceptisons
        TypeError,
        SyntaxError,
        IndexError,
        )

def _create_log_file(LOGFILE=LOGFILE) -> Path:
    if not LOGFILE.exists():
        timestamp=datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H:%M:%S-%d/%m/%Y")
        LOGDIR.mkdir(exist_ok=True)
        with open(LOGFILE,"x") as x:
            x.write(dedent(f"""
            ================================
              Logs da raspagem do Poral de
              Convênios e Parcerias do RS
                    {timestamp}
            =================================
            """))
    print(f"Log inicializado em {LOGFILE}")
    return LOGFILE

def print_and_log(arg:Any,log_file=LOGFILE) -> None:
    """Escreve para stdout e para o arquivo de log"""
    timestamp=datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H:%M:%S-%d/%m/%Y")
    line_arg:str=dedent(f"{timestamp}: {arg}")    #print
    print(line_arg)
    with open(log_file,"a") as a:
        a.write(f"{line_arg}\n")
    
