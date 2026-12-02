"""
RSGovScrapper:
---
1. Vai ao site informado; 
2. Procura por elementos específicos da na página html;
3. Faz a busca a partir de critérios definidos (realizando as buscas em modo simples e duplo);
4. Salva os dados em CSV (ou PDF no caso do portal que apenas possui isso).
---
#### Portais Implementado
- [Portal de Parcerias](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ParceriaFirmada-PESQUISAR_OUT.aspx)
- [Portal de Convênios](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ConvenioFirmado-PESQUISAR_OUT.aspx)
- [Dispenda de Eligibilidade Bonito <  2025](https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades)
- [Portal de Chamamentos Públicos](https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalEditalConvenio-PESQUISAR_OUT.aspx)
- [Dispenda de Eligibilidade Feio   >= 2025](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=1) 
**TESTES PENDENDTES**
---
#### Portais Não implementados:
Motivo: Não possuem dados dos órgãos necessários para minha pesquisa (SPGG/SEDUC)
- [Intenção de Recisão](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=2)
- [Manifestação de Interesse](https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalMisConvenio-Pesquisar_Out.aspx)
"""
import csv
import re
import sys
from pathlib import Path
from textwrap import dedent
from time import sleep
from typing import Any

import pandas as pd
import selenium.webdriver.remote.errorhandler as sel_error
from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from rs_gov_scrapper.defaults import OUTPATH, URLS, print_and_log, sel_errors_and_others

csv.field_size_limit(new_limit=sys.maxsize)
RE_CSV_FILTER=re.compile(r'Total:|Exercício Parceria')

class RSGovScrapper:
    """
    RSGovScrapper:
    ---
    1. Vai ao site informado; 
    2. Procura por elementos específicos da na página html;
    3. Faz a busca a partir de critérios definidos (realizando as buscas em modo simples e duplo);
    4. Salva os dados em CSV (ou PDF no caso do portal que apenas possui isso).
    ---
    #### Portais Implementado
    - [Portal de Parcerias](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ParceriaFirmada-PESQUISAR_OUT.aspx)
    - [Portal de Convênios](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ConvenioFirmado-PESQUISAR_OUT.aspx)
    - [Dispenda de Eligibilidade Bonito <  2025](https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades)
    - [Portal de Chamamentos Públicos](https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalEditalConvenio-PESQUISAR_OUT.aspx)
    - [Dispenda de Eligibilidade Feio   >= 2025](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=1) 
    **TESTES PENDENDTES**
    ---
    #### Portais Não implementados:
    
    Motivo: Não possuem dados dos órgãos necessários para minha pesquisa (SPGG/SEDUC)
    - [Intenção de Recisão](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=2)
    - [Manifestação de Interesse](https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalMisConvenio-Pesquisar_Out.aspx)
    """
    # Inicialização da classe
    def __init__(self, headless: bool = False)->None:
        """
        RSGovScrapper:
        ---
        1. Vai ao site informado; 
        2. Procura por elementos específicos da na página html;
        3. Faz a busca a partir de critérios definidos (realizando as buscas em modo simples e duplo);
        4. Salva os dados em CSV (ou PDF no caso do portal que apenas possui isso).
        ---
        #### Portais Implementado
        - [Portal de Parcerias](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ParceriaFirmada-PESQUISAR_OUT.aspx)
        - [Portal de Convênios](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ConvenioFirmado-PESQUISAR_OUT.aspx)
        - [Dispenda de Eligibilidade Bonito <  2025](https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades)
        - [Portal de Chamamentos Públicos](https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalEditalConvenio-PESQUISAR_OUT.aspx)
        - [Dispenda de Eligibilidade Feio   >= 2025](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=1) 
        **TESTES PENDENDTES**
        ---
        #### Portais Não implementados:
        Motivo: Não possuem dados dos órgãos necessários para minha pesquisa (SPGG/SEDUC)
        - [Intenção de Recisão](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=2)
        - [Manifestação de Interesse](https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalMisConvenio-Pesquisar_Out.aspx)
        """
        print_and_log("Inicializando scrapper")
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        self.driver = webdriver.Firefox(options=options)
        """
        Objeto do navegador
        """
        self.wait = WebDriverWait(self.driver, 30) # TimeOut Generoso
        """
        Objeto que ilustra a espera
        """
        self.sel_errors_and_others=sel_errors_and_others
        """
        Exceptions do Selenium
        """
    # Critério necessário
    @staticmethod
    def orgao_populado(driver:WebDriver)->int|bool:
        """Aguarda o f_CodOrgao option ser atualizado"""
        try:
            opcoes = driver.find_elements(By.CSS_SELECTOR, "#f_CodOrgao option")
            return len(opcoes) > 1   # "blank" + pelo menos uma real
        except sel_error.StaleElementReferenceException:
            return False  # se o DOM foi substituído, tenta de novo
    
    # Esperas
    def _waiter(self, EC_name:str,locator:tuple|WebElement) -> bool:
        """Lida com as opções de espera"""
        for i in range(3):
            try:
                match EC_name:
                    case "presence_of_element_located":
                        EC_var=EC.presence_of_element_located(locator)            # ty: ignore[invalid-argument-type]
                        WebDriverWait(self.driver,10).until(EC_var)
                    case "presence_of_all_elements_located":
                        EC_var=EC.presence_of_all_elements_located(locator) # ty: ignore[invalid-argument-type]
                        WebDriverWait(self.driver, 10).until(EC_var)
                    case "element_to_be_clickable":
                        EC_var=EC.element_to_be_clickable(locator)
                        WebDriverWait(self.driver,10).until(EC_var)
                    case "orgao_populado":
                        WebDriverWait(self.driver,10).until(RSGovScrapper.orgao_populado)
                    case _:
                        raise ValueError(f"EC_name desconhecido: {EC_name}")
                return True
            except self.sel_errors_and_others:
                if i == 2:
                    raise
                sleep(0.2)
        return False
    
    # Localizadores
    def _finder(self, locator:tuple[Any,Any]|WebElement, plural:bool=False) -> WebElement | list[WebElement]:
        """Lida com a localização de elementos. Busca e retorna o objeto.
        Implementa driver.find_element() e driver.find_elements() de modo chamável"""
        print_and_log(f"Localizando elemento: {locator}")
        for i in range(3):
            if not isinstance(locator,tuple):
                locator:tuple[Any]=(locator,)
            try:
                if plural != True:
                    elemento:WebElement = self.driver.find_element(*locator)
                else:
                    elemento:list[WebElement] = self.driver.find_elements(*locator)
                break
            except self.sel_errors_and_others:
                if i == 2:
                    raise    
                sleep(0.2)
        if elemento is not None:
            print_and_log(f"Elemento(s) {locator}, localizado(s)")
            #print_and_log(elemento)
            return elemento
        else:
            print_and_log(f"Elemento {locator} não localizado")
            return elemento
    
# Interação com elementos já localizados
    def extract_pipeline(
        self,
        primary_element:WebElement,
        ) -> list[dict[str,str|None]]|None:
        """Lida com a extração dos dados do site para um csv"""
    #Headers da tabela de Resultados
        try:
            self.wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "table")))  
            # Espera os elementos estarem presentes
            result_table = primary_element.find_element(By.TAG_NAME, "table")

            self.wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "thead")))  
            # Espera os headers da tabela estarem presentes
            thead = result_table.find_element(By.TAG_NAME, "thead")

            self.wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "tr")))  
            # Espera que a linha dos headers da tabela estejam presentes
            header_row = thead.find_element(By.TAG_NAME, "tr")

            # Condensa os headers em uma lista
            self.wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "th")))
            header_cells = header_row.find_elements(By.TAG_NAME, "th")
            headers = [cell.text.strip() for cell in header_cells]
            print_and_log(f"{len(headers)} headers encontrados: {headers}")
        except self.sel_errors_and_others as e:
            print_and_log(f"Erro ao encontrar os resultados do container de dados: {e}")
            return None

    # Dados
        rows_data = []
        try:
            self.wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "tbody")))
            print() 
            # Espera pelo corpcampos_o da tabela
            tbody = result_table.find_element(By.TAG_NAME, "tbody")
            self.wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "tr")))  
            data_rows = tbody.find_elements(By.TAG_NAME, "tr")
            for row in data_rows:
                self.wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "td")))  
                cells = row.find_elements(By.TAG_NAME, "td")
                if not cells:
                    continue
                row_dict = {}
                for i, cell in enumerate(cells):
                    col_name = headers[i] if i < len(headers) else f"col_{i}"
                    row_dict[col_name] = cell.text.strip()
                links = row.find_elements(By.TAG_NAME, "a")
                row_dict["Hyperlink"] = links[0].get_attribute("href") if links else ""
                rows_data.append(row_dict)
            return rows_data
        except self.sel_errors_and_others as e:
            print(e)
            return None

    def _element_inetraction(
        self,
        elemento:WebElement|list[WebElement],
        action:str|None,
        select_value:str|int=""
        ) -> bool|Select|WebElement|list[WebElement]|None:

        """Uma pipeline condensada para operar o navegador e a página (busca de elementos html)"""
        for i in range(3): #retries
            try:
                match action:
                    case "select_by_visible_text":
                        select_elemento=Select(elemento)  # ty: ignore[invalid-argument-type]
                        select_elemento.select_by_visible_text(select_value)  # ty: ignore[invalid-argument-type]
                    case "select_by_index":
                        select_elemento=Select(elemento) # ty: ignore[invalid-argument-type]
                        select_elemento.select_by_index(select_value)  # ty: ignore[invalid-argument-type]
                    case "click":         # O list_elements nunca chegará em click, tenho que agarntir isso
                        elemento.click()  # ty: ignore[unresolved-attribute] 
                    case "switch":
                        # Todos os portais tem frame zero, qualquer coisa só adicionar um parâmetro e mudar
                        self.driver.switch_to.frame(0)
                    case "input_text":
                        elemento.click()  # ty: ignore[unresolved-attribute]
                        ActionChains(self.driver)\
                            .send_keys_to_element(elemento,select_value).perform()  # ty: ignore[invalid-argument-type]
                    case None:
                        return elemento
                    case _:
                        raise ValueError(f"ação desconhecida: {action}")
                return True
            except self.sel_errors_and_others:
                if i == 2:
                    raise
        return False
        
    def element_pipeline(
        self,
        EC_name:str,
        locator:tuple|WebElement,
        action:str|None,
        finder_plural:bool=False,
        select_value:str|int="",
    ) -> bool | WebElement | list[WebElement] | Select |None:
        """
        Element Pipeline
        ---
        **Lógica padronizada para lidar com os elementos**
        
        Esta função é uma abstração que espera, localiza e interaje com os elementos das páginas
        Os argumentos dessa função são depois repassados para cada tipo específico de interação e
        procedimento que o programa realiza

        ---

        Args:
        EC_name:str

         - Marca qual a Expected Condition do Selenium a ser utilizada para a Espera
         - Implementadas:
             - "presence_of_element_located":
             - "presence_of_all_elements_located":
             - "element_to_be_clickable":
             - "orgao_populado" -> Opção customizada própria
        
        locator:tuple|WebElement
         - O identificador a se buscar, esperar e/ou interagir (tulpa (By.XX, 'name') ou fornecendo o WebElement)
        
        action:str|None
        - O nome da ação a ser executada
        - **Opções Implementadas**:
            - "select_by_visible_text" -> Seleciona a Opção do elemento Select a Partir do Texto da Tela
            - "select_by_index" -> Seleciona a Opção a Opção do elemento Select a Partir do índice interno
            - "click" -> Simula o clique
            - "switch" -> Troca para o DataFrame 0 (padrão em todos os sítios)
            - None -> retorna o elemento *per-se* sem interagir com ele

        finder_plural:bool
        - Default: False
            
         - Define se será buscado "all_elements" ou "element"

        select_value:str|int
        - Default=""

         - O valor a ser passado para a opção do elemento Select
         - **Implementados**:
            - select by index -> int
            - select by visible text -> str
        """
        try:
            if self._waiter(EC_name,locator):
                elemento: WebElement | list[WebElement]=self._finder(locator,finder_plural)
                elemento: bool | Select | WebElement | list[WebElement] | None=self._element_inetraction(elemento,action,select_value)
                return elemento
                # O elemento de _element_interaction deve ser
                # imediatamente retornado para evitar que saia
                # do escopo da função
        except self.sel_errors_and_others as e:
            print_and_log(f"{e}")
            print_and_log(dedent(f"""
            Pipeline do elemento {locator if locator else "None"} falhou.
            Dados da Chamada:
            elemento: {"None" if elemento is None else elemento}
            
            EC_name:{EC_name}
            action:{action if type(action) is str else "None"}
            finder_plural:{finder_plural}
            """))
            self.driver.quit()
            print_and_log("Saindo")
            return False

# Portal selecionado
    @staticmethod
    def portal_selected(key, data_url)-> None:
        """Printa o portal selecionado"""
        print_and_log(f"Selecionado: Portal de {key}")
        print_and_log(f"Url: {data_url}")
    
    def orgao_field_ugly_1(self, form_path:Path, year:None|int|str, want_name:str)->bool:    
        """
        Gera a lista de órgãos e seleciona o orgão pedido informado
        """
    # Lista de Órgãos
        success=False
        Orgao_field = self.element_pipeline(
            "orgao_populado",
            (By.ID, "f_CodOrgao"),
            None
        )
        Orgao_Options = Orgao_field.find_elements(By.TAG_NAME, "option")  # ty: ignore[unresolved-attribute]
        table_org = [{"Orgão": opcao.text.strip()} for opcao in Orgao_Options]
        df_orgao = pd.DataFrame(table_org)
        csv_path_orgao = form_path/f"{year}_OrgaoOptions.csv"
        df_orgao.to_csv(csv_path_orgao, index=False)
        print_and_log("Opções salvas como tabela em CSV!")
        print_and_log("Arquivo de opções de Órgãos salvo em:")
        print_and_log(f"{csv_path_orgao}")
        
    # Checa se o nome do Órgão está na lista, se não, vai embora
        linha:pd.DataFrame = df_orgao.copy().index[df_orgao.copy()["Orgão"] == want_name]
        if linha.empty:
            print_and_log(f"Nome não encontrado: {want_name}")
            return success

        try:          
           self.element_pipeline(
                "element_to_be_clickable",
                (By.ID, "f_CodOrgao"),
                "select_by_visible_text",
                select_value=want_name
            )
        except self.sel_errors_and_others as e:
            print_and_log(f"Error ao selecionar o orgão: {e}")
            return success
        success = True
        return success

    def click_buscar(self)->bool: 
        """Clicar buscar (Robusto para evitar probelemas)"""
        success=False
        try:
            self.element_pipeline(
                "element_to_be_clickable",
                (By.ID, "btPesquisar"),
                "click"
            )
        except self.sel_errors_and_others as e:
            print_and_log(f"Error: {e}")
            print_and_log("Clique normal falhou, tentando clique JS")
            try:
                click_buscar=self.element_pipeline(
                "element_to_be_clickable",
                (By.ID, "btPesquisar"),
                None
                )
                self.driver.execute_script("arguments[0].click();", click_buscar)
            except self.sel_errors_and_others as e:
                print_and_log(f"JavaScript click also failed: {e}")
                return success
        success = True
        return success

    @staticmethod
    def clean_csv(form_path:Path) -> Path:    
        """
        Remove as linhas finais
        """
        print_and_log("Iniciando limpeza do CSV")
        form_path_noext=str(form_path)[:-4]
        clean=form_path_noext.join("_clean.csv")
        _csv=form_path
        print_and_log("Iniciando limpeza")
        with open(_csv,"r", newline='') as csvfile,\
            open (clean, "w",newline='') as outfile:

            reader = csv.reader(csvfile, delimiter=';', quotechar='"')
            writer = csv.writer(outfile, delimiter=';', quoting=csv.QUOTE_ALL,quotechar='"')
            
            for row in reader:
                print(row)
                match_a=RE_CSV_FILTER.match(row[1])
                match_b=RE_CSV_FILTER.match(row[1])

                if match_a or match_b:
                    continue
                writer.writerow(row)
            
            print_and_log("Arquivo limpo, removendo anterior")
            return form_path
            
# Salvamento
    def saving(
        self,
        rows_data:list[dict[str,str|None]],
        form_path:Path,
        year:int|None,
        want_name:str
    ) -> tuple[bool, Path]:
        """Salva rows_data em um csv"""
        df_search = pd.DataFrame(rows_data)
        print_and_log(f"Localizaram-se {len(df_search)} linhas com dados.")
        print_and_log(df_search)
        try:
            csv_path_search = form_path/f"{year}_{year}_{want_name.lower()\
                .replace(" ","_")}_searchresults.csv"
            print_and_log("Caminho para o CSV montado")
            df_search.to_csv(
                csv_path_search,
                sep=";",
                index=False,
                quoting=csv.QUOTE_ALL,
                quotechar='"'
            )

            print_and_log(f"CSV salvo em {csv_path_search}")
        
        except sel_errors_and_others as e:
            print_and_log(e)
            print_and_log("Erro ao Salvar, retornando mais cedo")
        
        # Limpeza do CSV
        form_path= RSGovScrapper.clean_csv(form_path)
        
        success:bool= True
        sleep(1)
        return success, form_path

    # Lógica de interação com o Portal de convênios e de parcerias
    def exec_parc_conv(
        self,
        want_name:str,
        year:int|None,
        data_url:str,
        form_path:Path,
        url_key:str,
        )->bool|None:
        """Lógica de execução para o portal de convênios e o portal de parcerias""" 
        success=False
        RSGovScrapper.portal_selected(url_key, data_url)
        if url_key == "Parcerias":
            name_ano_dropdown_1=(By.ID,"f_Ex")
        elif url_key == "Convênios":
            name_ano_dropdown_1=(By.ID,"f_CodExercicio")
        print_and_log("Primeiro dropdown campo: \"_CodExercicioConvenio\"")
        print_and_log(f"Segundo dropdown campo: \"{name_ano_dropdown_1}\"")
        
    # Campos dropdowns dos anos
        try:
            if year is None:
                self.element_pipeline(
                    "presence_of_all_elements_located",
                    (By.ID, "f_CodExercicioConvenio"), 
                    "select_by_index",
                    select_value=0
                )
            else:
                self.element_pipeline(
                "presence_of_element_located",
                (By.ID, "f_CodExercicioConvenio"), 
                "select_by_visible_text",
                select_value=str(year)
            )
        except self.sel_errors_and_others as e:
            print_and_log(f"Error selecting the first year option: {e}")
            return success
        try:
            self.element_pipeline( #Parcerias
            "element_to_be_clickable",
            name_ano_dropdown_1, 
            "select_by_visible_text",
            select_value=str(year)
            )
        except self.sel_errors_and_others as e:
            print_and_log(f"Error selecting the second year option: {e}")
            return success
        print_and_log(f"Primeiro dropdown: {year}")
        print_and_log(f"Segundo dropdown: {year}")  

        org_success=self.orgao_field_ugly_1(form_path, year, want_name)

        if org_success is False:
            print_and_log("Falha ao Localizar elemento 'Orgão'")
            return success
        
        click_success=self.click_buscar()

        if click_success is False:
            print_and_log("Falha ao Clicar")
            return success

    def portal_chamamento(self, year:int, url_key:str, data_url:str, want_name:str, form_path)->bool:
        """Portal de Chamamento do RS"""
        success:bool=False
        #f_ExPortalEditalConvenio

        RSGovScrapper.portal_selected(url_key, data_url)

        try:
            el=self.element_pipeline(
            "presence_of_all_elements_located",
            (By.ID,"f_ExPortalEditalConvenio"),
            "select_by_visible_text",
            False,
            str(year)
            )
            print_and_log(f"Para o Chamamentos de {year}, {el} foi encontrado")
            click_success=self.click_buscar()
            
            if click_success is False:
                print_and_log("Falha ao Clicar")
                return success
            
            org_success=self.orgao_field_ugly_1(form_path, year, want_name)
            
            if org_success is False:
                print_and_log("Falha ao Clicar")
                return success
        
        except self.sel_errors_and_others as e:
            print_and_log(f"Error: {e}")
            return success
                
        success:bool= True
        sleep(1)
        return success
    
    # Seguir daqui
    def portal_inexigibilidae_feio(self, year, data_url, passing_num, url_key) -> bool:
        success=False
        
        RSGovScrapper.portal_selected(url_key, data_url)

        #f_CodOrgao
        self.element_pipeline(
            "presence_of_element_located",
            (By.NAME, "f_CodOrgao"),
            "input_text",
            False,
            str(passing_num)
        )

        #f_CtrDthInc
        date_start=f"01/01/{year}"
        self.element_pipeline(
            "presence_of_element_located",
            (By.NAME, "f_CtrDthInc"),
            "input_text",
            False,
            date_start
        )

        #f_DtFimPublicao
        date_end=f"31/12/{year}"
        self.element_pipeline(
            "presence_of_element_located",
            (By.NAME, "f_CtrDthInc"),
            "input_text",
            False,
            date_end
        )

        print_and_log(f"Datas selecionadas: Início: {date_start} ; Final: {date_end}")

        click_success=self.click_buscar()

        if click_success is False:
               print_and_log("Falha ao Clicar")
               return success

        success=True
        sleep(1)
        return success
        
# Função Extratora do ASP.net (form .aspx)
    def scrapper(self, want_name:str, year:int, data_url:str) -> tuple[bool,str|None,str|None]:
        """
        Scrapper
        ---
        
        Desc:
        
        Função Extratora que controla todas as subfunções e lógicas da classe `RSGovScrapper`.
        Controla o navegador, vai ao site, executa a busca e salva os dados em CSV
        ---

        Args:

        want_name:str
        
        year:int
        
        data_url:str
        """
        # Garante que o primeiro só abre uma janela
        success:bool=False
        
        # Vai ao Site
        self.driver.get(data_url)
        
        # Portal de Dispensa de Licitação (Website) 
        # Manda ir embora e usar a função de outro lugar pois não é mais ASP.net e sim um site comum
        # com a lógica e resultados bem diferentes
        if data_url == "https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades":
            print_and_log("Definindo lógica de extração a partir do portal")
            RSGovScrapper.portal_selected("Dispensas de Licitação (Bonito)",data_url)
            if year < 2020 or year > 2024:
                print_and_log("AVISO!!!!")
                print_and_log(f"Este portal {data_url} tem apenas dados de 2020 à 2024")
            from rs_gov_scrapper.subscrappers.dispensas_bonito import (
                dispensas_bonito,
            )
            return dispensas_bonito(False,self.driver,self.wait)

        # Muda para o Data Frame 0
        self.element_pipeline(
            "presence_of_all_elements_located",
            (By.TAG_NAME, "frame"),
            "switch",
            finder_plural=True
        )
        print_and_log("Mudou para o frame 0.")

    # Pega o nome do formulário e do site
        site_name:str=self.driver.title
        site_name = site_name.replace(" ", "-").replace("f_","").replace("FPE---","").lower()                                            
        
        # Procura o formulário de pesquisa na página
        form=self.element_pipeline(
            "presence_of_element_located",
            (By.TAG_NAME, "form"),
            None
        )

        if form is None:
            raise RuntimeError("formulário não encontrado")

        form_tries:int=3
        while form_tries > 0:
            try:
                form_name:str|None = form.get_attribute("name")  # ty: ignore[unresolved-attribute]
                form_name:str=form_name.replace("f_","").replace("frm","").lower()  # ty: ignore[unresolved-attribute]
                wait_form=self.wait.until(EC.element_to_be_clickable(form))  # ty: ignore[invalid-argument-type]
                if wait_form is not False and form_name is not None:
                    break
            except sel_error.StaleElementReferenceException:
                form_tries+=1
                print_and_log("Formulário fico stale, tentando novamente")
                print_and_log(f"Tentativas: {form_tries}/3")
                form=self.element_pipeline(
                "presence_of_element_located",
                (By.TAG_NAME, "form"),
                None
                )
                if form_tries>=3 and form_name is None:
                    print_and_log("Formulário não encontrado após rechecagem")
                    print_and_log("Tente novamente mais tarde")
                    return success, None, None
    
    # Cria a pasta para os resultados
        form_name:str=form_name if form_name is not None else site_name
        portal_path: Path=OUTPATH/f"{site_name}"
        form_path: Path=portal_path/form_name
        form_path.mkdir(parents=True, exist_ok=True)
        
        print_and_log(f"Pasta criada para o formulário: {form_path}")

        #=========================================================
        # Lógica portais se divide a partir aqui
        #=========================================================        
        print_and_log("Definindo lógica de extração a partir do portal")
        
        # Early return para o bonito de Dispensas e Licitações
        if data_url == "https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=1":
            print_and_log("Abrindo naveador para acessar o banco de dados")        
            print_and_log("AVISO!!!!")
            print_and_log(f"Este portal {data_url} tem apenas dados a partir de 2025")
            
            if year < 2025:
                print_and_log(f"{year} não possuem dados para este portal")
                return False, None, None
            
            print_and_log(f"Definindo índice para {want_name}")
            from rs_gov_scrapper.defaults import ORGAOS_JS
            passing_num = next((k for k, v in ORGAOS_JS.items() if v.strip() == want_name.strip()), None)
            if passing_num is None:
                print_and_log("Órgão não localizado")
                print_and_log("Verifique se o órgão existe ou encontra-se na lista a seguir:")
                for i, v in enumerate(ORGAOS_JS.values()):
                    print_and_log(f"{i+1}:{v}")
                return False, None, None
        
        url_key = next((k for k, v in URLS.items() if v == data_url), None)
        match url_key:
            case "Parcerias":
                interact_success=self.exec_parc_conv(want_name, year, data_url,form_path,url_key)
            case "Convênios":
                interact_success=self.exec_parc_conv(want_name, year, data_url,form_path,url_key)
            case "Chamamentos":
                interact_success=self.portal_chamamento(year,url_key,data_url,want_name,form_path)
            case "Dispensas-Feio":
                interact_success=self.portal_inexigibilidae_feio(year,data_url,passing_num,url_key)
            case _:
                print("Portal não suportado")
                interact_success=False
    
    #  Um retorno cedo em 
        if interact_success is False:
            print_and_log("Algo deu errado com a Interação")
            print_and_log("Retornando mais cedo")
            return success, None, None

    # Buscar dados na página e organizar em tabela csv        
        # Coleta o elemento dos resultados
        results_container=self.element_pipeline(
            "presence_of_all_elements_located",
            (By.ID, "dadosContainer"),
            None
        )
        # Gerar Csv
        rows_data=self.extract_pipeline(results_container)  # ty: ignore[invalid-argument-type]
        if rows_data is None:
            print_and_log("A busca não retornou resultados. Cheque os logs e as buscas")
            return success, None, None
        
        # Salvar no CSV
        saved, form_path=self.saving(rows_data,form_path,year,want_name)
        if saved is False:
            print_and_log("Problemas para salvar os arquivos")
            return success, None, None
 
        return success, form_name, str(form_path)