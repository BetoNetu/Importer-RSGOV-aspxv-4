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
    "Chamamentos": "https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalEditalConvenio-PESQUISAR_OUT.aspx",
    "Dispensas-Feio":"https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=1",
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

ORGAOS_JS: dict[int, str]={
    1: "ASSEMBLEIA LEGISLATIVA",
    2: "TRIBUNAL DE CONTAS DO ESTADO",
    3: "TRIBUNAL DE JUSTICA",
    4: "SECRETARIA DA RECONSTRUCAO GAUCHA",
    5: "SECRETARIA DO MEIO AMBIENTE E INFRAESTRUTURA",
    6: "SECRETARIA DE SISTEMAS PENAL E SOCIOEDUCATIVO",
    7: "JUSTICA MILITAR DO ESTADO",
    8: "GOVERNO DO ESTADO",
    9: "MINISTERIO PUBLICO",
    10: "PROCURADORIA-GERAL DO ESTADO",
    11: "SECRETARIA DA CULTURA",
    12: "SECRETARIA DA SEGURANCA PUBLICA",
    13: "SECRETARIA DE PLANEJAMENTO, GOVERNANCA E GESTAO",
    14: "SECRETARIA DA FAZENDA",
    15: "SECRETARIA DA AGRICULTURA, PECUARIA, PRODUCAO SUSTENTAVEL E IRRIGACAO",
    16: "SECRETARIA DE DESENVOLVIMENTO ECONOMICO",
    17: "SECRETARIA DE HABITACAO E REGULARIZACAO FUNDIARIA",
    18: "SECRETARIA DE LOGISTICA E TRANSPORTES",
    19: "SECRETARIA DA EDUCACAO",
    20: "SECRETARIA DA SAUDE",
    21: "SECRETARIA DE DESENVOLVIMENTO SOCIAL",
    22: "SECRETARIA DE OBRAS PUBLICAS",
    23: "SECRETARIA DE TURISMO",
    24: "SECRETARIA DA MULHER",
    25: "SECRETARIA DE INOVACAO, CIENCIA E TECNOLOGIA",
    26: "SECRETARIA DE DESENVOLVIMENTO URBANO E METROPOLITANO",
    27: "CONSELHO ESTADUAL DE EDUCACAO",
    28: "SECRETARIA DE JUSTICA, CIDADANIA E DIREITOS HUMANOS",
    29: "SECRETARIA DO ESPORTE E LAZER",
    30: "DEFENSORIA PUBLICA DO ESTADO",
    31: "SECRETARIA DE DESENVOLVIMENTO RURAL",
    32: "SECRETARIA DE TRABALHO E DESENVOLVIMENTO PROFISSIONAL",
    33: "ENCARGOS FINANCEIROS DO ESTADO",
    34: "RESERVA DE CONTINGENCIA",
    35: "DEPARTAMENTO AUTONOMO DE ESTRADAS DE RODAGEM",
    36: "SUPERINTENDENCIA DE PORTOS E HIDROVIAS",
    37: "ESCRITORIO DE DESENVOLVIMENTO DE PROJETOS",
    38: "INSTITUTO RIOGRANDENSE DO ARROZ",
    39: "AGENCIA ESTADUAL DE REGULACAO DOS SERVICOS PUBLICOS DELEGADOS DO RS",
    40: "INSTITUTO DE PREVIDENCIA DO ESTADO DO RIO GRANDE DO SUL",
    41: "INSTITUTO DE ASSISTENCIA A SAUDE DOS SERVIDORES PUBLICOS DO RIO GRANDE DO SUL",
    42: "INSTITUTO DE PREVIDENCIA DO ESTADO DO RIO GRANDE DO SUL",
    43: "SUPERINTENDENCIA DO PORTO DE RIO GRANDE",
    44: "DEPARTAMENTO ESTADUAL DE TRANSITO",
    45: "JUNTA COMERCIAL, INDUSTRIAL E SERVICOS DO RIO GRANDE DO SUL",
    47: "FUNDACAO DE ESPORTE E LAZER DO RIO GRANDE DO SUL",
    48: "FUNDACAO DE PROTECAO ESPECIAL DO RIO GRANDE DO SUL",
    50: "UNIVERSIDADE ESTADUAL DO RIO GRANDE DO SUL",
    51: "FUNDACAO DE AMPARO A PESQUISA DO ESTADO DO RIO GRANDE DO SUL",
    52: "FUNDACAO DE CIENCIA E TECNOLOGIA",
    53: "FUNDACAO DE ECONOMIA E ESTATISTICA SIEGFRIED EMANUEL HEUSER",
    54: "FUNDACAO PARA O DESENVOLVIMENTO DE RECURSOS HUMANOS",
    55: "FUNDACAO DE ARTICULACAO E DESENVOLVIMENTO DE POLITICAS PUBLICAS PARA PPD E PPAH",
    56: "FUNDACAO ESCOLA TECNICA LIBERATO SALZANO VIEIRA DA CUNHA",
    57: "FUNDACAO ORQUESTRA SINFONICA DE PORTO ALEGRE",
    58: "FUNDACAO DE ATENDIMENTO SOCIO-EDUCATIVO DO RIO GRANDE DO SUL",
    59: "FUNDACAO GAUCHA DO TRABALHO E ACAO SOCIAL",
    61: "FUNDACAO ZOOBOTANICA DO RIO GRANDE DO SUL",
    62: "FUNDACAO INSTITUTO GAUCHO DE TRADICAO E FOLCLORE",
    64: "FUNDACAO ESTADUAL DE PLANEJAMENTO METROPOLITANO E REGIONAL",
    65: "FUNDACAO PIRATINI",
    66: "FUNDACAO TEATRO SAO PEDRO",
    67: "FUNDACAO ESTADUAL DE PROTECAO AMBIENTAL HENRIQUE LUIS ROESSLER",
    68: "FUNDACAO ESTADUAL DE PESQUISA AGROPECUARIA",
    69: "FUNDACAO ESTADUAL DE PRODUCAO E PESQUISA EM SAUDE",
    70: "COMPANHIA UNIAO DE SEGUROS GERAIS",
    71: "BANCO DO ESTADO DO RIO GRANDE DO SUL S/A",
    72: "BANCO DE DESENVOLVIMENTO DO ESTADO DO RIO GRANDE DO SUL",
    73: "BANRISUL S/A CORRETORA DE VALORES MOBILIARIOS E CAMBIO",
    74: "CENTRAIS DE ABASTECIMENTO DO RIO GRANDE DO SUL S.A",
    75: "CAIXA DE ADMINISTRACAO DA DIVIDA PUBLICA ESTADUAL S.A.",
    76: "COMPANHIA DE DESENVOLVIMENTO INDUSTRIAL E COMERCIAL DO RIO GRANDE DO SUL",
    77: "BANRISUL ARMAZENS GERAIS S.A.",
    78: "BANRISUL DISTRIBUIDORA DE TITULOS E VALORES MOBILIARIOS SA.",
    79: "COMPANHIA DE GAS DO ESTADO DO RIO GRANDE DO SUL",
    80: "COMPANHIA ESTADUAL DE GERACAO DE ENERGIA ELETRICA",
    81: "COMPANHIA RIOGRANDENSE DE TELECOMUNICACOES",
    82: "COMPANHIA RIOGRANDENSE DE MINERACAO",
    83: "COMPANHIA DE INDUSTRIAS ELETRO-QUIMICAS",
    84: "COMPANHIA ESTADUAL DE SILOS E ARMAZENS",
    85: "COMPANHIA DE HABITACAO DO ESTADO DO RIO GRANDE DO SUL",
    86: "COMPANHIA ESTADUAL DE DISTRIBUICAO DE ENERGIA ELETRICA",
    87: "COMPANHIA RIOGRANDENSE DE SANEAMENTO",
    88: "COMPANHIA RIO-GRANDENSE DE ARTES GRAFICAS",
    89: "CENTRO DE TECNOLOGIA DA INFORMACAO E COMUNICACAO DO ESTADO DO RIO GRANDE DO SUL",
    90: "BADESUL DESENVOLVIMENTO S.A. - AGENCIA DE FOMENTO/RS",
    91: "BANRISUL SEGURIDADE PARTICIPACOES S.A.",
    92: "BANRISUL SOLUCOES EM PAGAMENTOS S.A",
    93: "PORTOS RS",
    94: "BANRISUL CORRETORA DE SEGUROS S.A.",
    95: "BANRISUL S/A ADMINISTRADORA DE CONSORCIOS",
    96: "EMPRESA GAUCHA DE RODOVIAS S/A",
    97: "COMPANHIA DE GERACAO TERMICA DE ENERGIA ELETRICA",
    98: "REPRES. DO GOV. DO EST.DO RIO GRANDE DO SUL EM BRASILIA - DF",
    99: "ASS. RIOGRANDENSE DE EMPREENDIMENTOS DE ASSISTENCIA TECNICA E EXTENSAO RURAL",
}
"""
Necessário pois os demais portais MIS, Intenção de Recisão e Inexigibilidade (Versão "Feia"), possuem seleção de órgãos via JavaScript,
demandando uma complexidade maior que necessitaria a mudança de foco de janela, precisando verificar integração ao Sistema Operacional e/ou
implantação de JavaScript, portanto a criação do Dict é a maneira "menos ruim" de fazer isso
"""

def _create_log_file(LOGFILE:Path=LOGFILE) -> Path|None:
    """
    # print_and_log
    ---

    ## Description:
    
    Cria o arquivo de log
    
    ---

    Args:

    arg:Any
    
    log_file = LOGFILE
    
    ---
    ## Output

    LOGFILE:pathlib.Path|None

    ---
    
    ## Declaration:

    ```python
    _create_log_file(LOGFILE:Path=LOGFILE) -> Path|None
    ```
    """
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

def print_and_log(arg:Any,log_file = LOGFILE) -> None:
    """
    # print_and_log
    ---

    ## Description:
    
    Escreve para stdout e para o arquivo de log
    
    ---

    Args:

    arg:Any
    
    log_file = LOGFILE
    
    ---
    ## Output

    _:None

    ---
    
    ## Declaration:

    ```python
    print_and_log(arg:Any, log_file = LOGFILE) -> None
    ```
    """
    timestamp=datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H:%M:%S-%d/%m/%Y")
    line_arg:str=dedent(f"{timestamp}: {arg}")    #print
    print(line_arg)
    with open(log_file,"a") as a:
        a.write(f"{line_arg}\n")
    
