# UNIVERSIDADE ESTADUAL DE GOIÁS

## PATRICK OLIVEIRA VAGETTI

# IA ÁQUILA: DESENVOLVIMENTO DE UM ASSISTENTE INTELIGENTE BASEADO EM RAG PARA SUPORTE A USUÁRIOS INICIANTES NO WINDOWS 11

**GOIÂNIA**
**2026**

---

---

# PATRICK OLIVEIRA VAGETTI

# IA ÁQUILA: DESENVOLVIMENTO DE UM ASSISTENTE INTELIGENTE BASEADO EM RAG PARA SUPORTE A USUÁRIOS INICIANTES NO WINDOWS 11

Projeto apresentado como requisito parcial para a disciplina de Trabalho de Conclusão de Curso I, do curso de Sistema de Informação, da Universidade Estadual de Goiás.

**Orientador:** Prof. Braully Rocha da Silva

**GOIÂNIA**
**2026**

---

---

## SUMÁRIO

| Seção | Título |
| --- | --- |
| 1 | INTRODUÇÃO — 4 |
| 2 | PROBLEMA — 5 |
| 3 | OBJETIVOS — 6 |
| 4 | JUSTIFICATIVA — 7 |
| 5 | VIABILIDADE TÉCNICA — 8 |
| 6 | FUNDAMENTAÇÃO TEÓRICA — 9 |
| 7 | METODOLOGIA — 10 |
| 8 | ENGENHARIA REVERSA DE REQUISITOS — 11 |
| 9 | DOCUMENTAÇÃO DOS REQUISITOS — 12 |
| 10 | DOCUMENTAÇÃO DA ARQUITETURA — 13 |
| 11 | DOCUMENTAÇÃO DAS TELAS — 14 |
| 12 | DIAGRAMAS DE ARQUITETURA — 15 |
| 13 | CONCLUSÃO — 16 |
| - | REFERÊNCIAS — 17 |

---

---

## 1 INTRODUÇÃO

Desenvolvimento de uma Inteligência Artificial denominada **Áquila**, voltada para auxiliar usuários iniciantes na utilização do sistema operacional Windows 11. A solução consiste em um assistente conversacional inteligente que reside permanentemente no canto inferior direito da tela, integrado ao ambiente de trabalho do usuário como aplicação em segundo plano. A IA utiliza a técnica de Recuperação Aumentada de Geração (Retrieval-Augmented Generation — RAG) para indexar e consultar a documentação oficial do Windows 11, fornecendo respostas precisas, contextuais e orientadas ao passo a passo sobre dúvidas operacionais. Adicionalmente, o assistente possui capacidade de captura e análise da tela do usuário, permitindo identificar o contexto visual atual e oferecer orientações específicas ao que está sendo exibido.

---

## 2 PROBLEMA

De que forma um assistente inteligente baseado em Recuperação Aumentada de Geração, integrado à documentação oficial do Windows 11 e ao contexto visual da tela, pode melhorar a autonomia e a compreensão de usuários iniciantes na execução de tarefas básicas no sistema operacional?

---

## 3 OBJETIVOS

### 3.1 OBJETIVO GERAL

Desenvolver a IA Áquila, uma aplicação de suporte inteligente ao Windows 11 que utiliza RAG sobre a documentação oficial para responder dúvidas operacionais de usuários iniciantes, com contextualização visual da tela em tempo real.

### 3.2 OBJETIVOS ESPECÍFICOS

- Levantar os principais desafios enfrentados por usuários iniciantes na utilização do Windows 11;
- Projetar a arquitetura funcional da IA Áquila, contemplando interface, pipeline RAG e análise de tela;
- Implementar a indexação vetorial da documentação oficial do Windows 11;
- Desenvolver uma interface conversacional flutuante para interação com o usuário;
- Implementar módulo de captura de tela para contextualização das respostas;
- Avaliar a usabilidade, clareza das respostas e efetividade da solução com usuários iniciantes;
- Analisar os resultados obtidos e identificar limitações e possibilidades de evolução do sistema.

---

## 4 JUSTIFICATIVA

A inclusão digital é um desafio contemporâneo: o simples acesso à tecnologia não garante domínio operacional. O Windows 11 é um sistema operacional amplamente utilizado em computadores pessoais, porém uma parcela de seus usuários apresenta dificuldades em tarefas básicas. Soluções de suporte tradicionais impõem ao usuário a busca ativa por documentação ou a dependência de terceiros, o que reforça a exclusão digital. A IA Áquila propõe uma abordagem inovadora ao integrar três tecnologias consolidadas: RAG, PLN e análise de captura de tela. O projeto busca atuar como ferramenta de apoio à alfabetização digital, reduzindo barreiras de uso e promovendo maior autonomia tecnológica.

---

## 5 VIABILIDADE TÉCNICA

A implementação da IA Áquila apresenta viabilidade técnica sólida, apoiando-se em componentes de software maduros e amplamente documentados. O projeto combina a orquestração de informações via RAG e a interpretação de contexto visual. Serão utilizadas ferramentas como **Python**, bibliotecas de PLN (spaCy, NLTK), frameworks de interface gráfica (PyQt) e bancos vetoriais como ChromaDB.

---

## 6 FUNDAMENTAÇÃO TEÓRICA

A fundamentação teórica baseia-se em conceitos de Inteligência Artificial e agentes inteligentes, Deep Learning e modelos de linguagem de grande escala (LLMs), Processamento de Linguagem Natural (PLN) e a arquitetura de Recuperação Aumentada de Geração (RAG). Segundo Russell e Norvig (2021), a IA pode ser entendida como a capacidade de um agente de perceber seu ambiente e tomar ações que maximizem suas chances de sucesso.

---

## 7 METODOLOGIA

A metodologia adotada será baseada no desenvolvimento ágil, com ciclos iterativos de implementação e avaliação. O projeto será dividido em fases: levantamento bibliográfico, modelagem da arquitetura, implementação do pipeline de RAG, desenvolvimento da interface de chat flutuante, implementação do módulo de captura e análise de tela, testes com usuários iniciantes e análise de usabilidade.

---

## 8 ENGENHARIA REVERSA DE REQUISITOS

*[Espaço reservado para o conteúdo da Engenharia Reversa de Requisitos]*

---

## 9 DOCUMENTAÇÃO DOS REQUISITOS

*[Espaço reservado para a Documentação dos Requisitos Funcionais e Não Funcionais]*

---

## 10 DOCUMENTAÇÃO DA ARQUITETURA

*[Espaço reservado para a descrição técnica da arquitetura do sistema]*

---

## 11 DOCUMENTAÇÃO DAS TELAS

*[Espaço reservado para os protótipos e descrição das telas da interface conversacional]*

---

## 12 DIAGRAMAS DE ARQUITETURA: CLASSE, UTILIDADE E ESTADO

*[Espaço reservado para a inclusão dos diagramas UML de Classe, Utilidade e Estados]*

---

## 13 CONCLUSÃO

*[Espaço reservado para as considerações finais e conclusão do trabalho]*

---

## REFERÊNCIAS

- GOODFELLOW, I.; BENGIO, Y.; COURVILLE, A. **Deep Learning**. Cambridge: MIT Press, 2016.
- JURAFSKY, D.; MARTIN, J. H. **Speech and Language Processing**. 2023.
- LEWIS, P. et al. **Retrieval-augmented generation for knowledge-intensive nlp tasks**. In: Advances in Neural Information Processing Systems, 2020.
- Microsoft. **Documentação oficial do Windows 11**. 2026.
- PRESSMAN, R. S. **Engenharia de Software: uma abordagem profissional**. 8. ed. Porto Alegre: AMGH, 2016.
- RUSSELL, S. J.; NORVIG, P. **Inteligência Artificial: uma abordagem moderna**. 4. ed. Rio de Janeiro: LTC, 2021.
- VASWANI, A. et al. **Attention is all you need**. In: Advances in Neural Information Processing Systems, 2017.
