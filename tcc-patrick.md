---
title: "PRÉ-PROJETO TCC1 - IA ÁQUILA"
subtitle: "Assistente Inteligente de Suporte ao Windows 11 com Recuperação Aumentada de Geração (RAG)"
lang: pt-BR
toc: true
numbersections: true
---

# PRÉ-PROJETO DE TCC1

## Tema

Desenvolvimento de uma Inteligência Artificial denominada Áquila, voltada para auxiliar usuários iniciantes na utilização do sistema operacional Windows 11. A solução consiste em um assistente conversacional inteligente que reside permanentemente no canto inferior direito da tela, integrado ao ambiente de trabalho do usuário como aplicação em segundo plano. A IA utiliza a técnica de Recuperação Aumentada de Geração (RAG - Retrieval-Augmented Generation) para indexar e consultar a documentação oficial do Windows 11, fornecendo respostas precisas, contextuais e orientadas ao passo a passo sobre dúvidas operacionais. Adicionalmente, o assistente possui capacidade de captura e análise da tela do usuário, permitindo identificar o contexto visual atual e oferecer orientações específicas ao que está sendo exibido.

## Delimitação

O estudo será delimitado ao desenvolvimento e implementação da IA Áquila no ambiente do sistema operacional Windows 11, com foco em usuários com baixo nível de alfabetização digital. Serão abordados:

- Interface de chat flutuante fixada no canto inferior direito da tela, executada continuamente em segundo plano
- Pipeline de RAG para indexação e recuperação de conteúdo da documentação oficial do Windows 11
- Processamento de linguagem natural (PLN) para interpretação de perguntas em linguagem cotidiana
- Captura e análise da tela do usuário para contextualização das respostas

Não serão abordados: alterações profundas no sistema operacional, suporte corporativo complexo ou desenvolvimento de novo sistema operacional. O reconhecimento de voz poderá ser implementado como diferencial em fases futuras do projeto, não sendo objeto do escopo atual.

# Problema

## Pergunta de pesquisa

Como o desenvolvimento de uma Inteligência Artificial baseada em RAG pode fornecer suporte contextualizado e acessível a usuários iniciantes do sistema operacional Windows 11, utilizando a documentação oficial como base de conhecimento e o contexto visual da tela como elemento orientador?

Muitos usuários possuem acesso a computadores, mas não dominam funções básicas do sistema operacional, gerando insegurança, dependência de terceiros e baixa produtividade. As soluções de suporte disponíveis frequentemente exigem que o usuário busque documentação por conta própria em interfaces não adaptadas ao seu nível de conhecimento. A proposta investiga como uma IA assistiva, capaz de consultar dinamicamente a documentação oficial via RAG e de observar o estado atual da tela, pode entregar respostas precisas e contextualmente relevantes sem exigir conhecimento prévio do usuário.

# Objetivos

## Objetivo geral

Desenvolver a IA Áquila, uma aplicação de suporte inteligente ao Windows 11 que utiliza RAG sobre a documentação oficial para responder dúvidas operacionais de usuários iniciantes, com contextualização visual da tela em tempo real.

## Objetivos específicos

- Projetar a arquitetura funcional da IA Áquila, incluindo o pipeline de RAG e o módulo de análise de tela
- Implementar a indexação vetorial da documentação oficial do Windows 11 para uso como base de conhecimento
- Desenvolver a interface de chat flutuante em Python, persistente em segundo plano no Windows 11
- Implementar o módulo de captura e interpretação de tela para contextualização das respostas
- Avaliar a usabilidade e eficiência da solução com usuários iniciantes

## Justificativa

A inclusão digital é um desafio contemporâneo: o simples acesso à tecnologia não garante domínio operacional. O Windows 11 é o sistema operacional de desktop mais utilizado mundialmente, porém uma parcela significativa de seus usuários apresenta dificuldades em tarefas básicas. Soluções de suporte tradicionais impõem ao usuário a busca ativa por documentação ou a dependência de terceiros, o que reforça a exclusão digital. A IA Áquila propõe uma abordagem inovadora ao integrar três tecnologias consolidadas: Recuperação Aumentada de Geração (RAG), que garante respostas fundamentadas na documentação oficial; Processamento de Linguagem Natural (PLN), que permite a interação em linguagem cotidiana; e análise de captura de tela, que elimina a necessidade de o usuário descrever verbalmente o que está vendo. A aplicação opera em segundo plano e está sempre acessível no canto inferior direito da tela, reduzindo a barreira de acesso ao suporte. O projeto articula Inteligência Artificial, Interação Humano-Computador e Engenharia de Software, contribuindo para a autonomia digital de usuários iniciantes.


## Viabilidade Técnica

A implementação da IA Áquila apresenta viabilidade técnica sólida, apoiando-se em componentes de software maduros e amplamente documentados. O projeto combina a orquestração de informações via RAG e a interpretação de contexto visual.

- **Arquitetura (RAG + Visão Computacional):** O sistema será estruturado em uma camada de percepção (front-end e captura de tela) e uma camada de processamento (back-end em Python integrado a modelos de linguagem e vetorização). O pipeline de RAG atuará na busca semântica de informações.
- **Seleção de Stack:**
    - **LLM / Banco Vetorial:** Utilização de modelos fundacionais via API (como OpenAI GPT-4o ou Anthropic Claude 3.5, devido à capacidade multimodal) ou modelos locais (como Llama 3, caso haja hardware disponível). O banco vetorial será o ChromaDB ou FAISS, por sua eficiência em aplicações locais.
    - **Visão Computacional e Interface:** A captura de tela será feita com bibliotecas como Pillow ou PyAutoGUI, e a análise será preferencialmente delegada ao LLM multimodal (com fallback para OCR, como PyTesseract). A interface flutuante será construída com CustomTkinter ou PyQt6, garantindo compatibilidade nativa.
    - **Backend/Frontend:** A orquestração do fluxo (Backend) usará Python com frameworks como LangChain ou LlamaIndex, enquanto o Frontend será a interface desktop flutuante.
- **Custo Computacional e Infraestrutura:** A abordagem via APIs transfere o processamento pesado para nuvem, exigindo do usuário apenas conectividade com a internet e recursos mínimos para a interface. O processamento local exigiria infraestrutura com GPU dedicada (ex.: NVIDIA RTX).
- **Riscos Técnicos:** Os principais riscos envolvem a latência de rede na comunicação com as APIs, potenciais alucinações da IA (mitigadas pelo RAG), e questões de privacidade e segurança com a captura de tela (necessitando de ofuscação de dados e consentimento).


<!-- BRAULLY: Movi para cá -->

## Ferramentas e tecnologias

Python; bibliotecas de Processamento de Linguagem Natural (spaCy, NLTK); frameworks de interface gráfica 2D compatíveis com Windows 11 (Tkinter, PyQt); bibliotecas de busca vetorial para implementação do pipeline RAG (FAISS, ChromaDB); modelos de linguagem de grande escala via API (ex.: OpenAI, Anthropic ou modelos locais); bibliotecas de captura de tela (Pillow, PyAutoGUI); sistema de empacotamento para execução em segundo plano no Windows 11.

## Base de conhecimento

Documentação oficial do Windows 11 disponibilizada pela Microsoft, processada e indexada vetorialmente para uso no pipeline de RAG.

# Referências bibliográficas

## Estrutura

- Conceitos de Inteligência Artificial e Agentes Inteligentes (Russell; Norvig, 2021)
- Deep Learning e Modelos de Linguagem de Grande Escala (Goodfellow et al., 2016)
- Processamento de Linguagem Natural (Jurafsky; Martin, 2023)
- Arquitetura Transformer e Mecanismos de Atenção (Vaswani et al., 2017, "Attention Is All You Need")
- Recuperação Aumentada de Geração - RAG (Lewis et al., 2020)
- Interação Humano-Computador (IHC) e usabilidade
- Assistentes virtuais e sistemas conversacionais
- Inclusão e alfabetização digital
- Arquitetura de software para sistemas inteligentes em ambiente desktop
- Documentação oficial do Windows 11 (Microsoft)


**Inteligência Artificial (IA)**
Segundo Russell e Norvig (2021), a inteligência artificial pode ser entendida como a capacidade de um agente de perceber seu ambiente e tomar ações que maximizem suas chances de sucesso. No contexto do projeto Áquila, a IA é aplicada para criar um assistente inteligente que compreende as dúvidas dos usuários iniciantes do Windows 11 e fornece respostas precisas, utilizando a documentação oficial.

**Agentes Inteligentes**
Um agente inteligente é qualquer sistema que percebe o seu ambiente através de sensores e age sobre ele através de atuadores (RUSSELL; NORVIG, 2021). No projeto Áquila, o agente é o assistente: seus sensores são as entradas de texto e a captura de tela, e seus atuadores são as respostas textuais e orientações exibidas.

**Deep Learning e Modelos de Linguagem de Grande Escala (LLMs)**
De acordo com Goodfellow et al. (2016), o aprendizado profundo é uma subárea baseada em redes neurais com múltiplas camadas. Os LLMs, utilizando a arquitetura Transformer (VASWANI et al., 2017), são treinados em grandes volumes de texto. Na IA Áquila, eles funcionam como o motor cognitivo principal para compreender perguntas complexas e gerar respostas didáticas.

**Processamento de Linguagem Natural (PLN)**
Conforme Jurafsky e Martin (2023), o PLN estuda a interação entre computadores e as linguagens humanas. No sistema, técnicas de PLN transformam a linguagem coloquial dos usuários iniciantes em representações estruturadas para a busca na base de conhecimento.

**Recuperação Aumentada de Geração (RAG)**
Descrito por Lewis et al. (2020), o RAG aprimora modelos de linguagem fornecendo acesso a uma base externa e atualizada. No Áquila, o RAG evita que a IA crie respostas incorretas (alucinações) ao restringir suas respostas ao conteúdo previamente indexado da documentação oficial do Windows 11.


# Metodologia

<!-- ## Tipo de pesquisa

Pesquisa aplicada com desenvolvimento de software. -->

<!-- Adição Braully -->
Metodologia de desenvolvimento ágil, com ciclos iterativos de implementação e avaliação. O projeto será dividido em fases: levantamento bibliográfico, modelagem da arquitetura do sistema, implementação do pipeline de RAG, desenvolvimento da interface de chat flutuante, implementação do módulo de captura e análise de tela, testes com usuários iniciantes e análise de usabilidade.

## Procedimentos

Levantamento bibliográfico, modelagem da arquitetura do sistema, construção do pipeline de RAG, desenvolvimento do protótipo da interface de chat flutuante, implementação do módulo de captura e análise de tela, testes com usuários iniciantes e análise de usabilidade.



# Cronograma

## TCC1

- Definição e delimitação do tema: Março 2026
- Levantamento bibliográfico e estado da arte em RAG, PLN e assistentes conversacionais: Março a Abril 2026
- Estruturação do pré-projeto e fundamentação teórica: Maio a Junho 2026

## TCC2

- Modelagem detalhada da arquitetura do sistema: Agosto 2026
- Coleta, processamento e indexação da documentação oficial do Windows 11: Setembro 2026
- Implementação do pipeline de RAG e interface flutuante: Outubro 2026
- Desenvolvimento do módulo de captura de tela e testes de integração: Novembro 2026
- Testes com usuários iniciantes e análise de usabilidade: Novembro 2026
- Escrita final e defesa do trabalho: Dezembro 2026

## Referências

- GOODFELLOW, Ian; BENGIO, Yoshua; COURVILLE, Aaron. Deep Learning. MIT Press, 2016.
- JURAFSKY, Daniel; MARTIN, James H. Speech and Language Processing. 3. ed. rascunho online, 2023. Disponível em: <https://web.stanford.edu/~jurafsky/slp3/>. Acesso em: 2025.
- LEWIS, Patrick et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. In: Advances in Neural Information Processing Systems (NeurIPS), 2020.
- MICROSOFT. Documentação oficial do Windows 11. Disponível em: <https://docs.microsoft.com/pt-br/windows/>. Acesso em: 2025.
- PRESSMAN, Roger S. Engenharia de Software: Uma Abordagem Profissional. 8. ed. Porto Alegre: AMGH, 2016.
- RUSSELL, Stuart; NORVIG, Peter. Inteligência Artificial: Uma Abordagem Moderna. 4. ed. Rio de Janeiro: LTC, 2021.
- VASWANI, Ashish et al. Attention Is All You Need. In: Advances in Neural Information Processing Systems (NeurIPS), 2017.
