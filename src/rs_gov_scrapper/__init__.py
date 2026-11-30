#!./.venv/bin/python
"""#
**rs_gov_scrapper**

Scripts em Python para coleta e extração de dados de um portal web legado e mal estruturado do Governo do RS, 
com o objetivo de automatizar a obtenção de informações que seriam trabalhosas de coletar manualmente.

---

*Notas:*

- Este arquivo (src/rs_gov_scrapper/__init__.py) contêm apenas os elementos de chamada e inicialização do módulo
com a lógica principal estando em src/rs_gov_scrapper/scrapper.py
- utils/ contêm o código da limpeza dos logs
- subscrappers contêm a parte da lógica que foi retirada da classe para melhor leitura e desenvolvimento
"""
# -------------------------------------------------------------------------------------------------------------------
# Arquivo Principal: Faz a lógica inicial e chama a função extratora
# -------------------------------------------------------------------------------------------------------------------
import argparse
import re
import sys
import unicodedata
from time import sleep

from rs_gov_scrapper.defaults import LOGDIR, OUTPATH, URLS, print_and_log
from rs_gov_scrapper.scrapper import RSGovScrapper


def arguments() -> argparse.Namespace:
    """Coleta argumentos"""
    parser=argparse.ArgumentParser(
        prog="RSGovScrapperConvParc",
        description="Vai ao Portal de Convênios e Parceria e busca pelo URL informado",
        epilog="Caso não passe nenhuma opção você poderá informar os valores pelo terminal"
    )
    parser.add_argument('-A','--ano-inicial',default=2018,help="informa o ano de início da busca")
    parser.add_argument('-a','--ano-final',default=2025,help="informa o ano final da busca")
    parser.add_argument('-u','--url',help="url do formulário de busca", default=None)
    parser.add_argument('-o','--orgao',default="Secretaria da Educação",help="o orgão que deja pesquisar")
    parser.add_argument('-c','--clear-logs',help='exclui todo o conteúdo da pasta log/ e sai')
    
    args=parser.parse_args()
    
    if args.clear_logs is not None:
        from rs_gov_scrapper.utils import clear_logs
        clear_logs()
        sys.exit(1)
    return args

def user_inputs(args:argparse.Namespace)->tuple[list[str],int,int,str]:
    print(args)
# Pegando inputs

# Url
    data_urls=[]
    for _, v in URLS:
        data_urls.append(v)
    
    url=args.url
    
    if isinstance(url,str):
        data_urls=[url]
        
# Ano inicial
    ano_inicial=args.ano_inicial
    if ano_inicial <= 2000:
        ano_inicial = int(input('Coloque o ano de início da busca: ').strip())
    
#Ano Final
    ano_final=args.ano_final
    if ano_final <= 2000:
        ano_final = int(input('Coloque o ano final da busca: ').strip())
    
# Normalizando nome da secretaria/orgão
    orgao_name:str=args.orgao
    if not orgao_name:
        orgao_name:str= input("Qual órgão deseja pesquisar?")
    want_name_decomposed = unicodedata.normalize("NFD", orgao_name)
    orgao_name=re.sub(r"[\u0300-\u036f]", "", want_name_decomposed)
    orgao_name=orgao_name.upper()

    return data_urls, ano_inicial, ano_final, orgao_name

def Processing()->None:
    args=arguments()
    data_urls, ano_inicial, ano_final, orgao_name= user_inputs(args)

    OUTPATH.mkdir(exist_ok=True)
    LOGDIR.mkdir(exist_ok=True)
    
    # range(i,j) = [i, i+1,i+2, ..., j-1]
    # ṕor isso  ano_final+1
    years:range=range(ano_inicial,(ano_final+1),1)
    print(years)
    # Mandar fazer direto as urls
    for url in data_urls:
        # Faz esse check apenas uma vez por url
        check=url.startswith('https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades/')
        
        sair_dos_anos=False
        
        if check:
                url='https://www.convenioseparcerias.rs.gov.br/dispensas-e-inexigibilidades/'
                sair_dos_anos:bool|None=True
        for each in years:
            # Sempre o double mode pois o outro campo de ano é só para liberar
            # o Campo dos órgãos. Além disso ele serve de "subfiltro", ele libera
            # apenas os órgãos que tem naquele ano (o que é honestamente um design 
            # pouco intuitivo). Sem contar o limite de 1000 entradas por chamada
            year0, year1 = each, each
            label=f"Processando Ano: {each}         " if not check else "Processando Ano: 2020-2024      "
            print_and_log("----------------------------------------------")
            print_and_log(f"---     {label}---")
            print_and_log("----------------------------------------------")
            if not check:
                print_and_log(f"Órgão: {orgao_name}")
            s = RSGovScrapper()
            extraction_success, site_name, form_name = s.scrapper(orgao_name, year0, year1, url)

            if extraction_success is not True and len(years) > 1:
                print_and_log(f"Falha para o ano {each}, recomenda-se revisão manual. Continuando para o próximo...")
            elif extraction_success is not True and len(years) < 1:
                print_and_log(f"Problemas com o ano {each}, recomenda-se revisão manual")    
            elif extraction_success is True:
                print_and_log(f"Todos os anos processados para {site_name}.")
                print_and_log(f"Dados salvos em: {form_name}")
            if len(years) > 1 and each != ano_final:
                for idx in range(5): # Python é 0 indexed
                    print(f"\rAguardando:{5-(idx+1):3d}",end="",flush=True); sleep(1)
                print()
                # Esse if só ativa quando check ocorrer
                
                if sair_dos_anos is True:
                    break # Faz o bonito sair cedo do loop dos anos, pois ele passa apenas uma vez
                
                print_and_log("Indo para o próximo...")
                
def main() -> None:
    """Main extremament simplificada para lidar com Ctrl+C de modo limpo e gracioso"""
    try:
        Processing()
        input("Pressione Enter para sair...")
    except KeyboardInterrupt:
        print("\nCtrl+C pressionado, parando script")
        print("Caso tenha tendado copiar/colar algo use Ctrl+Shift+<Tecla> ou o scroll do mouse (colar apenas)")
        sys.exit(0)
    except Exception as e:
        print_and_log(e)
        raise

if __name__ == "__main__":
    main()