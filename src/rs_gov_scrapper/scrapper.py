"""### Scrapper:
1. Vai ao site informado; 
2. Procura por elementos específicos da na página html;
3. Faz a busca a partir de critérios definidos (realizando as buscas em modo simples e duplo);
4. Salva os dados em CSV (ou PDF no caso do portal que apenas possui isso).
---
#### Implementado

- [Portal de Parcerias](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ParceriaFirmada-PESQUISAR_OUT.aspx)
- [Portal de Convênios](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-ConvenioFirmado-PESQUISAR_OUT.aspx)
- [Dispenda de Eligibilidade Bonito <  2025](https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades)
- [Portal de Chamamentos Públicos]("https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalEditalConvenio-PESQUISAR_OUT.aspx")
**TESTES PENDENDTES**
---
#### To-do

- [Dispenda de Eligibilidade Feio   >= 2025](https://portalfpe.sefaz.rs.gov.br/SefaConv/APL/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PORTALPUBLICACAOCONVENIO-Pesquisar_Out.aspx?chave=1) 
- [Intenção de Recisão](https://www.convenioseparcerias.rs.gov.br/intencoes-de-rescisao-dos-termos-de-colaboracao-e-de-fomento)
- [Manifestação de Interesse](https://portalfpe.sefaz.rs.gov.br/sefaconv/apl/FPE-Transacao.aspx?/SefaConv/APL/ProgramasNet/FPE-PortalMisConvenio-Pesquisar_Out.aspx)

"""
import csv
import sys
from pathlib import Path
from textwrap import dedent
from time import sleep
from typing import Any

import pandas as pd
import selenium.webdriver.remote.errorhandler as sel_error
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver

#from selenium.webdriver.firefox import options as Options
#from selenium.webdriver.firefox import service as Service
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from rs_gov_scrapper.defaults import OUTPATH, URLS, print_and_log, sel_errors_and_others


class RSGovScrapper:
    """
    Clase contendo toda a lógica do scrapper
    """
    # Inicialização da classe
    def __init__(self, headless: bool = False)->None:
        """Inicia o navegador e variáveis importantes"""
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
        Exceptions dos Selenium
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
            self.driver.quit()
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
        for i in range(3):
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
        """Lógica padronizada para lidar com os elementos"""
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
            sys.exit(1)

# Portal selecionado
    @staticmethod
    def portal_selected(key, data_url)-> None:
        """Printa o portal selecionado"""
        print_and_log(f"Selecionado: Portal de {key}")
        print_and_log(f"Url: {data_url}")

# Lógica de interação com o Portal de convênios e de parcerias
    def exec_parc_conv(
        self,
        want_name:str,
        year0:int|None,
        year1:int,
        data_url:str,
        form_path:Path,
        url_key:str,
        form_name:str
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
            if year0 is None:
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
                select_value=str(year0)
                )
        except self.sel_errors_and_others as e:
            print_and_log(f"Error selecting the first year option: {e}")
            return success
        try:
            self.element_pipeline( #Parcerias
            "element_to_be_clickable",
            name_ano_dropdown_1, 
            "select_by_visible_text",
            select_value=str(year1)
            )
        except self.sel_errors_and_others as e:
            print_and_log(f"Error selecting the second year option: {e}")
            return success
        print_and_log(f"Primeiro dropdown: {year0 if year0 is not None else "None"}")
        print_and_log(f"Segundo dropdown: {year1}")  
        
    # Lista de Órgãos
        Orgao_field = self.element_pipeline(
            "orgao_populado",
            (By.ID, "f_CodOrgao"),
            None
        )
        Orgao_Options = Orgao_field.find_elements(By.TAG_NAME, "option")  # ty: ignore[unresolved-attribute]
        table_org = [{"Orgão": opcao.text.strip()} for opcao in Orgao_Options]
        df_orgao = pd.DataFrame(table_org)
        csv_path_orgao = form_path/f"{year0 if year0 is not None else "None"}_{year1}_OrgaoOptions.csv"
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

        click_success=self.click_buscar()

        if click_success is not True:
            print_and_log("Falha ao Clicar")
            return success

        print_and_log(f"Processamento de {form_name} concluído, aguardando dados")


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

# Salvamento
    def saving(
        self,
        rows_data:list[dict[str,str|None]],
        form_path:Path,
        year0:int|None,
        year1:int,
        want_name:str
    )->bool:
        """Salva as rows_data em um csv"""
        df_search = pd.DataFrame(rows_data)
        print_and_log(f"Localizaram-se {len(df_search)} linhas com dados.")
        print_and_log(df_search)
        csv_path_search = form_path/f"{year0 if year0 is not None else "None"}_{year1}_{want_name.lower()}_searchresults.csv"
        df_search.to_csv(csv_path_search, index=False,quoting=csv.QUOTE_ALL,quotechar='"')
        
        #End Browser session
        self.driver.quit()
        print_and_log("Navegador fechado.")
        success:bool= True
        sleep(1)
        return success

    def portal_chamamento(self, year1:int, url_key:str, data_url:str)->bool:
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
            str(year1)
            )
            print_and_log(f"Para o Chamamentos de {year1}, {el} foi encontrado")
            click_success=self.click_buscar()
            
            if click_success is not True:
                print_and_log("Falha ao Clicar")
                return success

        except self.sel_errors_and_others as e:
            print_and_log(f"Error: {e}")
            return success
                
        success:bool= True
        sleep(1)
        return success

# Função Extratora do ASP.net (form .aspx)
    def scrapper(self, want_name:str, year0:int, year1:int, data_url:str) -> tuple[bool,str|None,str|None]:
        """Função Extratora. Controla o navegador, vai ao site, executa a busca e salva os dados em CSV"""
        # Garante que o primeiro só abre uma janela
        success:bool=False
        
        # Manda ir embora e usar a função de outro lugar pois não é mais ASP.net e sim um site comum
        # com a lógica e resultados bem diferentes
        if data_url == "https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades":
            print_and_log("Definindo lógica de extração a partir do portal")
            RSGovScrapper.portal_selected("Dispensas de Licitação (Bonito)",data_url)
            if year1 < 2020 or year1 > 2024 or year0 < 2020 or year0 > 2024:
                print_and_log("AVISO!!!!")
                print_and_log(f"Este portal {data_url} tem apenas dados de 2020 à 2024")
            from rs_gov_scrapper.subscrappers.dispensas_bonito import (
                dispensas_bonito,
            )
            return dispensas_bonito(False,self.driver,self.wait)
        
        
        # Vai ao Site
        print_and_log("Abrindo naveador para acessar o banco de dados")
        self.driver.get(data_url)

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
        
        print_and_log(f"Pasta criada para o site: {form_path}")

#=========================================================
# Lógica portais pode se divide a partir aqui
#=========================================================
        
        print_and_log("Definindo lógica de extração a partir do portal")
        url_key = next((k for k, v in URLS.items() if v == data_url), None)
        match url_key:
            case "Parcerias":
                interact_success=self.exec_parc_conv(want_name, year0, year1, data_url,form_path,url_key,form_name)
            case "Convênios":
                interact_success=self.exec_parc_conv(want_name, year0, year1, data_url,form_path,url_key,form_name)
            case "Chamamentos":
                interact_success=self.portal_chamamento(year1,url_key,data_url)
            case _:
                interact_success=False
    # Um retorno cedo
        if interact_success is False:
            print_and_log("Something went wrong with the interaction")
            print_and_log("Returning early")
            return success, None, None

    # Buscar dados na página e organizar em tabela csv        
        results_container=self.element_pipeline(
            "presence_of_all_elements_located",
            (By.ID, "dadosContainer"),
            None
        )
        rows_data=self.extract_pipeline(results_container)  # ty: ignore[invalid-argument-type]
        if rows_data is None:
            print_and_log("A busca não retornou resultados")
            return success, None, None
        saved=self.saving(rows_data,form_path,year0,year1,want_name)
        if saved is False:
            print_and_log("Problemas para salvar os arquivos")
            return success, None, None
    # Gearar o Data Frame e salvar no CSV
        return success, site_name, str(form_path)