# 🌱 AgroAnalytics: Inteligência Governamental para Segurança Alimentar

![Status](https://img.shields.io/badge/Status-Produção-success?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Parquet](https://img.shields.io/badge/Apache_Parquet-Big_Data-orange?style=for-the-badge)

Este projeto consiste em um pipeline completo de Engenharia de Dados e *Business Intelligence* aplicado à gestão de políticas públicas. A plataforma consolida e analisa microdados do IBGE para monitorar a capilaridade de compras institucionais de alimentos em mais de 5.500 municípios brasileiros. Acesso em: https://monitoramento-pnae-1.streamlit.app/

---

## 1. Visão Geral e Contexto Estratégico

A segurança alimentar e o fortalecimento da agricultura familiar dependem intrinsecamente da eficácia de dois grandes programas federais:
* **PNAE (Programa Nacional de Alimentação Escolar):** Lei nº 11.947/2009.
* **PAA (Programa de Aquisição de Alimentos):** Lei nº 14.628/2023.

O objetivo deste projeto foi extrair dados brutos da **Pesquisa de Informações Básicas Municipais (MUNIC/IBGE/2023)** e transformá-los em um Dashboard Interativo. A ferramenta permite a gestores públicos identificar gargalos na cobertura destes programas, cruzando a adesão com o porte populacional e a localização geográfica de cada município.

---

## 2. Demonstração da Aplicação

O aplicativo foi desenvolvido com foco na experiência do usuário (UX) e na clareza cognitiva dos dados, utilizando o framework Streamlit com design customizado.

<p align="center">
  <img src="assets/example.gif" alt="Demonstração do Dashboard AgroAnalytics">
  <br>
  <em>*Navegação fluida entre os filtros geográficos, indicadores de performance (KPIs) e o mapa de calor de densidade populacional.*</em>
</p>

---

## 3. Arquitetura de Engenharia de Dados (ETL)

O rigor científico do projeto é sustentado por um pipeline de processamento de dados (ETL) robusto, que converte planilhas formatadas para leitura humana em um **Data Product** otimizado para algoritmos.

1. **Extract (Extração):** Ingestão de dados brutos (`tabela10384.xlsx`) via SIDRA/IBGE, ignorando metadados não estruturados.
2. **Transform (Transformação):** * **Sanitização de Schema:** Aplicação de Regex para padronizar nomes de colunas (remoção de acentos e adoção de *snake_case*).
   * **Tratamento de Exceções:** Conversão de caracteres tipográficos do IBGE (ex: hífens representando zero) em zeros matemáticos `0`, permitindo o cálculo vetorial.
   * **Type Casting:** Conversão estrita de métricas para `int64` e variáveis geográficas para `category`, otimizando a alocação de memória RAM em mais de 60%.
3. **Load (Carga):** Persistência do DataFrame final em formato **Apache Parquet** com compressão *Snappy*. Esta escolha arquitetural (armazenamento colunar) garante leituras ultrarrápidas pelo frontend da aplicação.

---

## 4. Funcionalidades e Relatórios Automatizados

Além da visualização em tela, o AgroAnalytics atua como um gerador de relatórios executivos sob demanda. O sistema gera documentos estruturados com base nos filtros aplicados pelo usuário no momento da consulta.

📄 **[Clique aqui para visualizar um Exemplo de Relatório PDF gerado pelo sistema](assets/report.pdf)**

* **Ranking de Adesão:** Gráficos de barra e Donut chart evidenciando a concentração de políticas públicas em estados chave (ex: Hegemonia de Minas Gerais e São Paulo).
* **Matriz de Densidade (Heatmap):** Uma visualização avançada que cruza o *Tipo de Programa* com o *Porte do Município* (< 5k a > 500k habitantes), revelando nichos de atuação.

---

## 5. Próximos Passos: Aplicações de Machine Learning (Visão de Futuro)

Com a base de dados consolidada e tratada nesta fase descritiva, o projeto abre portas para modelagens preditivas e prescritivas em Inteligência Artificial:

* **Clusterização (K-Means / DBSCAN):** Segmentar municípios em "Grupos de Maturidade" baseados na simultaneidade de adesão a múltiplos programas (Federal + Estadual + Próprio), identificando padrões de autonomia financeira.
* **Detecção de Anomalias (Isolation Forest):** Identificar municípios "outliers" (ex: cidades de grande porte sem nenhum programa estadual reportado) para direcionar auditorias do Tribunal de Contas (TCU/TCE).
* **Sistemas de Recomendação:** Cruzar estes dados com índices de IDH e produção agrícola (PAM/IBGE) para recomendar a implantação prioritária do PAA em municípios com alta vulnerabilidade, mas com potencial de agricultura familiar subutilizado.

---

## 6. Stack Tecnológico

* **Linguagem:** Python 3.10+
* **Manipulação de Big Data:** Pandas, NumPy, PyArrow
* **Desenvolvimento Web & UI:** Streamlit
* **Data Visualization:** Plotly Graph Objects / Express
* **Geração de Relatórios:** FPDF2
* **Versionamento & Deploy:** Git, GitHub, Streamlit Community Cloud

---

## 7. Como Executar o Projeto Localmente

```bash
# 1. Clone o repositório
git clone [https://github.com/PedroLuizskt/monitoramento-pnae.git](https://github.com/PedroLuizskt/monitoramento-pnae.git)
cd monitoramento-pnae

# 2. Crie e ative o ambiente virtual
python -m venv venv
# No Windows: .\venv\Scripts\activate
# No Linux/Mac: source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Inicie o servidor do Dashboard
streamlit run app.py
````

## 8. Referências Técnicas e Bibliografia

O desenvolvimento desta aplicação foi pautado em documentações oficiais e capacitações de alto nível metodológico e arquitetural:

* **Documentação Oficial e Frameworks:**
  * [Streamlit Documentation](https://docs.streamlit.io/)
  * [Streamlit Shortcodes Reference](https://streamlit-emoji-shortcodes-streamlit-app-gwckff.streamlit.app/)

* **Web Design e Estilização (UI/UX):**
  * [Tutorial HTML - W3Schools](https://www.w3schools.com/html/)
  * [Tutorial CSS - W3Schools](https://www.w3schools.com/css/)

* **Estratégia de Dados e Arquitetura Cloud:**
  * [Storytelling, Dashboards e Técnicas de Apresentação Para Cientistas de Dados (Data Science Academy)](https://www.datascienceacademy.com.br/course/storytelling-dashboards-e-tecnicas-de-apresentacao-para-cientistas-de-dados)
  * [Arquiteto de Soluções de Cloud Computing com AWS (Data Science Academy)](https://www.datascienceacademy.com.br/course/arquiteto-de-solucoes-de-cloud-computing-com-aws)

---

## Autor

**Desenvolvido por Pedro Luiz**
*Engenheiro Florestal e Cientista de Dados Geoespaciais*

Especialista na interseção entre Geotecnologias, Inteligência de Dados, Agronegócio e formulação ou monitoramento de Políticas Públicas.

[LinkedIn: Pedro Luiz Rodrigues Vaz de Melo](https://www.linkedin.com/in/pedro-luiz-rodrigues-vaz-de-melo)

