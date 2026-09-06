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

A engenharia reversa de requisitos é a atividade de identificar os requisitos de um sistema a partir da análise de artefatos já existentes — sistemas legados, processos de trabalho, documentação e, sobretudo, o comportamento real dos usuários — em vez de partir de uma especificação formal prévia (PRESSMAN, 2016). No presente trabalho, essa técnica foi aplicada em duas frentes complementares: (i) sobre o **protótipo legado** da Áquila, originalmente desenvolvido para Linux e baseado em modelos locais (Ollama), para compreender quais capacidades já haviam sido construídas, quais deveriam ser mantidas, corrigidas ou descartadas; e (ii) sobre os **fluxos reais de suporte** enfrentados por usuários iniciantes do Windows 11, para descobrir quais necessidades o assistente deveria atender na prática antes da especificação dos requisitos.

### 8.1 FONTES DE EVIDÊNCIA

O levantamento de evidências foi conduzido a partir das seguintes fontes:

1. **Observação de usuários iniciantes em situações reais**: acompanhamento de familiares, colegas e usuários de telecentros realizando tarefas cotidianas no computador (abrir e instalar programas, conectar dispositivos, lidar com mensagens de erro), registro das dificuldades e das tentativas de solução.
2. **Análise de fóruns e comunidades de suporte**: levantamento das perguntas mais frequentes em canais de suporte e na comunidade oficial (Microsoft Support e Microsoft Learn), categorizando os incidentes reportados.
3. **Reversa dos fluxos de atendimento da documentação oficial**: decomposição dos passos a passo da Microsoft (configuração, atualização, recuperação de sistema, segurança) para identificar em quais pontos um usuário inexperiente tende a se perder — excesso de passos, terminologia técnica e caminhos de menu não evidentes.
4. **Análise do protótipo legado**: revisão do código original (Linux) para extrair capacidades funcionais já existentes — chat textual, síntese de voz, captura de tela, personagem animada e base RAG com ChromaDB — e identificar lacunas como ausência de reconhecimento de fala no escopo inicial e interface pouco acessível.

### 8.2 PRINCIPAIS DESCOBERTAS

A Tabela 1 resume as descobertas obtidas na engenharia reversa e as consequências que tiveram no projeto.

**Tabela 1 — Evidências coletadas e consequências no sistema**

| # | Descoberta observada | Consequência no projeto |
| --- | --- | --- |
| 1 | Usuários iniciantes usam linguagem coloquial e "como se fala com uma pessoa" | Interface conversacional em texto e voz, com agente orientado a responder de forma didática e paciente |
| 2 | Muitos usuários não sabem descrever tecnicamente o que veem na tela | Módulo de visão computacional (OCR + descrição de imagem) que fornece o contexto visual automaticamente |
| 3 | Dúvidas recorrem a atalhos, configurações e erros; usuários temem "quebrar" o sistema | Base de conhecimento com a documentação oficial via RAG e respostas orientadas a passos |
| 4 | A barreira de "abrir a documentação" impede o aprendizado autônomo | Assistente residente em segundo plano, sempre acessível no canto da tela |
| 5 | Digitar é difícil para parte dos usuários | Push-to-talk (F4) com reconhecimento de fala e feedback visual (estado "ouvindo") |
| 6 | Respostas longas perdem o foco | Síntese de voz com legendas sincronizadas palavra a palavra (efeito karaoke) |
| 7 | Mensagens de erro assustam | Identificação do contexto ativo (janela, versão do Windows) e tradução da situação para orientação direta |
| 8 | O protótipo legado exigia hardware com GPU para modelos locais | Migração para motor de linguagem via linha de comando com agente dedicado, reduzindo custo computacional local |
| 9 | Sem registro das ações, o usuário se sente inseguro | Log de ações realizado pela assistente e possibilidade de recuperação do histórico |
| 10 | A primeira execução é um momento de dúvida | Apresentação falada de boas-vindas com orientação sobre os atalhos (F3 e F4) |

### 8.3 DO PROBLEMA AO REQUISITO

Cada descoberta da Tabela 1 foi traduzida em requisitos mensuráveis, documentados na Seção 9. Por exemplo, a descoberta de que "o usuário não sabe descrever a tela" originou o requisito funcional de análise visual automática (RF6); a descoberta sobre a dificuldade de digitação originou o push-to-talk (RF4); e a exigência de funcionar em hardware modesto originou os requisitos não funcionais RNF2 e RNF4. Essa rastreabilidade garante que nenhum requisito tenha sido definido arbitrariamente, mas sim derivado de evidências observadas no mundo real.

---

## 9 DOCUMENTAÇÃO DOS REQUISITOS

Os requisitos a seguir foram elicitados a partir da engenharia reversa apresentada na Seção 8 e servem de base para a implementação, a arquitetura (Seção 10) e os diagramas (Seção 12). O ator principal do sistema é o **usuário iniciante**; o ator de apoio é o **próprio sistema assistente**, que percebe o ambiente (tela, janela ativa, voz) e age sobre ele (respostas textuais, fala e legenda).

### 9.1 REQUISITOS FUNCIONAIS

**Tabela 2 — Requisitos funcionais**

| Código | Descrição |
| --- | --- |
| RF1 | O sistema deve permitir que o usuário envie perguntas por **texto** em linguagem natural, com resposta em formato de conversa. |
| RF2 | O sistema deve **sintetizar as respostas por voz** (TTS) e reproduzi-las com sincronização de legendas. |
| RF3 | O sistema deve exibir **legendas sincronizadas palavra a palavra** (efeito karaoke), incluindo o texto completo da resposta dividido em segmentos por frase. |
| RF4 | O sistema deve permitir **interação por voz (push-to-talk)** por meio da tecla F4, convertendo a fala em texto (STT) e submetendo-o ao assistente. |
| RF5 | O sistema deve realizar **busca semântica (RAG)** na documentação oficial do Windows 11 e incluir o contexto recuperado na elaboração da resposta. |
| RF6 | O sistema deve **capturar e analisar a tela** (OCR e descrição de imagem) automaticamente quando a pergunta envolver conteúdo visual. |
| RF7 | O sistema deve identificar a **versão do Windows** e a **janela ativa** e informá-las ao motor de linguagem para resposta contextualizada. |
| RF8 | O sistema deve apresentar a **personagem animada** flutuante (estados ocioso e falando) que permanece visível sobre a área de trabalho. |
| RF9 | O sistema deve permitir **arrastar a personagem** livremente com o mouse, mantendo-a sempre dentro dos limites da tela (barreiras física). |
| RF10 | O sistema deve oferecer **dois modos de operação**: modo chat (F3 mostra/oculta a janela) e modo somente fala. |
| RF11 | O sistema deve oferecer **ícone na bandeja do sistema** com ações de mostrar/esconder, modos, início automático e saída. |
| RF12 | O sistema deve apresentar uma **mensagem de boas-vindas** na primeira execução e uma **apresentação falada** com legendas. |
| RF13 | O sistema deve exibir **mensagens transitórias** (avisos, erros de reconhecimento, avisos de microfone). |
| RF14 | O sistema deve **registrar as ações** realizadas (log) e permitir consultar o histórico. |
| RF15 | O sistema deve **verificar atualizações** ao iniciar, consultando a última versão publicada. |
| RF16 | O sistema deve permitir **iniciar automaticamente** com o sistema operacional. |
| RF17 | O sistema deve permitir **interromper** a resposta em andamento. |
| RF18 | O sistema deve exibir uma **notificação com prévia da captura** quando a tela for lida. |

### 9.2 REQUISITOS NÃO FUNCIONAIS

**Tabela 3 — Requisitos não funcionais**

| Código | Descrição |
| --- | --- |
| RNF1 | **Usabilidade**: a interface devem ser compreensível por usuários sem conhecimento técnico, com linguagem simples, sem jargão e com suporte a voz, texto e legenda concomitantemente. |
| RNF2 | **Performance**: o sistema deve ser responsivo em hardware de baixo custo (sem exigência de GPU dedicada), processando captura e síntese de voz em segundo plano sem travar a interface. |
| RNF3 | **Disponibilidade**: o sistema deve permanecer ativo em segundo plano mesmo com a janela de chat oculta, acessível pela bandeja. |
| RNF4 | **Portabilidade**: deve funcionar no Windows 11 e manter uma versão equivalente para Linux. |
| RNF5 | **Privacidade**: o OCR e a descrição visual são realizados localmente; o envio de dado a serviços de nuvem (reconhecimento de fala e motor de linguagem) deve ser apenas para processamento da consulta. |
| RNF6 | **Segurança**: o assistente atua como agente conversacional e não deve executar comandos no sistema por iniciativa própria, apenas mediante solicitação explícita. |
| RNF7 | **Compatibilidade**: implementação em Python 3.10+ com PyQt6, com dependências documentadas e instaláveis via script. |
| RNF8 | **Confiabilidade**: falhas de rede no STT ou no motor de linguagem devem gerar mensagens amigáveis e não interromper a aplicação. |

### 9.3 MATRIZ DE RASTREABILIDADE

A Tabela 4 associa cada descoberta da engenharia reversa (Seção 8) aos requisitos que a implementam.

**Tabela 4 — Rastreabilidade entre descobertas e requisitos**

| Descoberta (Seção 8) | Requisitos originados |
| --- | --- |
| 1 — Linguagem coloquial | RF1, RNF1 |
| 2 — Dificuldade de descrever a tela | RF6, RF18 |
| 3 — Dúvidas sobre atalhos/configurações/erros | RF5, RF7 |
| 4 — Barreira da documentação | RF8, RNF3 |
| 5 — Dificuldade de digitar | RF4, RF13 |
| 6 — Respostas longas perdem o foco | RF2, RF3 |
| 7 — Mensagens de erro assustam | RF7, RF6 |
| 8 — Exigência de GPU no legado | RNF2, RNF4 |
| 9 — Insegurança nas ações | RF14 |
| 10 — Primeira execução dúbia | RF12, RNF1 |

---

## 10 DOCUMENTAÇÃO DA ARQUITETURA

### 10.1 VISÃO GERAL

O sistema é organizado em camadas com responsabilidades bem delimitadas, separando a interação com o usuário (apresentação e percepção) do processamento cognitivo (RAG e motor de linguagem):

- **Camada de Apresentação**: janela de chat (PyQt6), personagem flutuante animada, legendas, notificações de captura, bandeja do sistema e indicadores de estado.
- **Camada de Percepção**: captura e análise da tela (visão), captura e reconhecimento de fala (STT) e identificação do contexto do sistema (versão do Windows, janela ativa).
- **Camada Cognitiva**: pipeline de Recuperação Aumentada de Geração (ChromaDB + embeddings) e orquestração do motor de linguagem responsável por elaborar a resposta.
- **Camada de Atuação**: síntese de voz (TTS) com sincronização de legendas e registro de ações.
- **Infraestrutura**: scripts de instalação, inicialização, empacotador (NSIS) e verificação automática de atualizações via GitHub Releases.

### 10.2 MÓDULOS DO SISTEMA

**Tabela 5 — Módulos e responsabilidades**

| Módulo | Arquivo | Responsabilidade |
| --- | --- | --- |
| `AquilaChat` | `windows/main.py` | Orquestração geral, interface de chat, teclas de atalho, bandeja, modos de operação. |
| `AquilaWorker` | `windows/main.py` | Thread de trabalho que executa a pergunta em segundo plano (QThread). |
| `HotkeyListener` | `windows/main.py` | Listener global de push-to-talk (F4) e alternância de chat (F3) via `pynput`. |
| `AquilaBrain` | `windows/brain.py` | RAG (ChromaDB + embeddings) e invocação do motor de linguagem via CLI. |
| `AquilaVision` | `windows/vision.py` | Captura de tela (MSS), OCR (EasyOCR) e conversão para Base64. |
| `AquilaVoice` | `windows/voice.py` | Síntese de voz (edge-tts), reprodução (miniaudio) e cache de áudio + tempos das palavras. |
| `AquilaSTT` / `AudioRecorder` | `windows/stt.py` | Reconhecimento de fala (Google Speech) e gravação do microfone em buffer com ganho automático. |
| `CharacterWidget` | `windows/character.py` | Personagem flutuante, animações, legendas karaoke, arrasto com barreiras de tela. |
| `CaptureNotification` | `windows/main.py` | Pop-up com prévia da captura de tela e animação de saída. |
| `AquilaVision/BLIP` | `windows/brain.py` | Legenda de imagem (descrição do que está na tela) via modelo BLIP. |
| `ActionLog` | `windows/main.py` | Registro e consulta das ações realizadas. |
| `win_utils` | `windows/win_utils.py` | Detecção da versão do Windows, informações do sistema e diagnóstico. |
| `scrape_windows_docs` | `scrape_windows_docs.py` | Coleta e indexação da documentação oficial para o RAG. |
| `auto_update` | `auto_update.py` | Verificação da última versão publicada no GitHub. |

### 10.3 PIPELINE DE RECUPERAÇÃO AUMENTADA DE GERAÇÃO (RAG)

O pipeline RAG é executado em duas etapas: **indexação** e **consulta**.

Na indexação, o script `scrape_windows_docs.py` baixa páginas oficiais da Microsoft (Support e Learn) por categoria — conceitos básicos, instalação e atualização, solução de problemas, segurança e versões. O conteúdo é extraído como texto puro com a biblioteca `trafilatura`, salvo com metadados (fonte e categoria), dividido em *chunks* de 500 caracteres com sobreposição de 50 (`RecursiveCharacterTextSplitter`) e então vetorizado com o modelo de embeddings `all-MiniLM-L6-v2` (Hugging Face). Os vetores são persistidos em um banco vetorial **ChromaDB** juntamente com metadados.

Na consulta, o `AquilaBrain` recebe a pergunta do usuário e executa `similarity_search` com os **três** trechos mais relevantes (`k = 3`). O contexto recuperado é inserido no prompt junto com outras pistas contextuais: versão do Windows detectada, título da janela ativa, texto OCR da tela e descrição visual (BLIP). O prompt completo é enviado ao motor de linguagem, que elabora a resposta fundamentada no contexto — restringindo-se à base indexada, o que mitiga alucinações.

### 10.4 MECANISMO DE RESPOSTA (MOTOR DE LINGUAGEM)

O motor de linguagem é invocado por meio da linha de comando (`opencode run`), com agente dedicado **"aquila"** e modelo `omniroute/auto/chat`, executado a partir da raiz do projeto para que o agente personalizado seja carregado corretamente. O resultado é capturado em formato JSON por evento, de onde o texto da resposta é extraído. O agente foi configurado com a regra de ouro de **responder diretamente** ao usuário, sem executar comandos no sistema por iniciativa própria — reforçando os requisitos de usabilidade (RNF1) e segurança (RNF6).

### 10.5 FLUXO DE INTERAÇÃO POR VOZ (PUSH-TO-TALK)

1. O usuário pressiona e segura **F4**; o `HotkeyListener` (thread própria) sinaliza o início da gravação.
2. O `AudioRecorder` grava o microfone em buffer de memória (16 kHz, mono), thread-safe.
3. Ao soltar F4, o áudio passa por **ganho automático** (`_normalize`, amplifica até 8x microfones de sinal fraco), é convertido para PCM 16-bit e enviado ao reconhecimento de fala do Google (pt-BR) via `AquilaSTT`.
4. O texto transcrito é submetido ao mesmo fluxo de pergunta — RAG, contexto visual (se necessário) e motor de linguagem.
5. A resposta é exibida no chat e sintetizada por voz (`edge-tts`, voz `pt-BR-ThalitaNeural`), com **WordBoundary** gerando os instantes de cada palavra. Os tempos alimentam o karaoke da personagem.

### 10.6 FLUXO DE ANÁLISE VISUAL

Quando a pergunta envolve conteúdo da tela (heurística de palavras-chave), o sistema captura o monitor principal (MSS), exibe um pop-up de prévia e envia a imagem para o contexto: (i) **OCR** com EasyOCR (português e inglês) extrai os textos visíveis; (ii) o modelo **BLIP** (`Salesforce/blip-image-captioning-base`) produz uma descrição geral da cena. Ambos entram no prompt. A imagem também é anexada à requisição do motor de linguagem quando disponível.

### 10.7 SINCRONIZAÇÃO DAS LEGENDAS (KARAOKE)

A resposta limpa é normalizada e alinhada aos tempos do TTS (`_compute_word_ranges`), depois dividida em segmentos — um por frase — no `_build_segments`. Um `QTimer` de 50 ms consulta o tempo decorrido (`QElapsedTimer`) e avança o segmento e a palavra em destaque. O texto é renderizado em HTML rico com a palavra atual em ciano e negrito (#00d4ff), e o restante em branco translúcido; entre parágrafos, o próximo segmento já é exibido atenuado para nunca deixar a legenda vazia. O alinhamento tolera palavras "extras" faladas pelo TTS, pulando-as sem quebrar as frases seguintes (robustez garantida por testes durante o desenvolvimento).

### 10.8 CONCORRÊNCIA

A interface PyQt6 roda na thread principal. As tarefas pesadas são isoladas: (i) `AquilaWorker` (QThread) processa a pergunta; (ii) uma thread dedicada reproduz a apresentação de voz de boas-vindas (com cache em disco do áudio e dos tempos das palavras); (iii) o `HotkeyListener` (QThread) monitora as teclas; (iv) a transcrição de fala roda em thread própria e notifica a interface por sinais (`pyqtSignal`). Essa separação evita o travamento da interface e respeita o RNF2.

---

## 11 DOCUMENTAÇÃO DAS TELAS

A interface é composta de duas janelas principais — a **janela de chat** e a **personagem flutuante** — além de notificações e do ícone da bandeja. O layout abaixo foi documentado de acordo com a implementação; capturas de tela reais podem ser inseridas em cada subseção.

### 11.1 JANELA DA PERSONAGEM FLUTUANTE (`CharacterWidget`)

Janela sem bordas (frameless) e transparente, sempre sobre as demais janelas. O sprite da personagem (≈180 px) é centralizado na janela (380 px) e apoiado na parte inferior; a área superior fica reservada para a legenda. A legenda é exibida **acima** da personagem quando ela está na metade inferior da tela e **abaixo** quando está na metade superior, de modo que o balão nunca se sobreponha à figura.

```
  Janela transparente (380 x N px)
  ┌──────────────────────────────────────┐
  │            (espaço vazio)             │
  │   ┌──────────────────────────────┐    │
  │   │        Legenda (balão)        │    │   ← acima da personagem
  │   └──────────────────────────────┘    │
  │            (espaço vazio)             │
  │              ┌──────┐                 │
  │              │ sprite │  (≈180px)      │   ← personagem animada
  │              └──────┘                 │
  └──────────────────────────────────────┘
```

Comportamentos:
- **Arrasto livre**: ao pressionar o mouse sobre a personagem, ela pode ser movida; a posição é preservada em disco (`settings.json`) e restaurada no próximo início.
- **Limites de tela**: barreiras verticais e laterais finas impedem que a personagem (e sua legenda) saiam das bordas do monitor.
- **Estados de animação**: ociosa (IDLE) e falando (SPEAK), trocadas conforme a atividade; ao falar, exibe o efeito karaoke na legenda.
- **Estado de escuta**: enquanto F4 está pressionado, um indicador "Ouvindo: \<texto parcial\>" é exibido no balão.

### 11.2 JANELA DE CHAT (`AquilaChat`)

Janela flutuante (padrão 300 x 450 px, redimensionável), translúcida, posicionada no canto inferior direito, com cantos arredondados. Compõe-se de:

- **Barra de título**: título "ÁQUILA IA" e botões Interromper (■), Tela cheia (▢) e Fechar (×). O botão ■ só aparece durante o processamento de uma resposta.
- **Área de conversa**: histórico com mensagens do usuário e da Áquila, renderizadas em Markdown (negrito, listas, blocos de código), com destaque visual para código.
- **Campo de entrada**: abaixo da conversa, com destaque de foco; envio pela tecla Enter.
- **Indicador de status**: rótulo animado que alterna mensagens progressivas ("pensando", "consultando base de conhecimento", "compilando resposta"...) e, ao falar, "Áquila está falando".

```
┌──────────────────────────────┐
│ ÁQUILA IA         ■ ▢ ×    │
├──────────────────────────────┤
│  🦅 Áquila: Olá! Como posso  │
│     ajudar?                   │
│  👤 Você: como abro uma pasta │
│  🦅 Áquila está pensando....  │
│                                │
│  (rolagem do histórico)        │
├──────────────────────────────┤
│ [ Escreva aqui...          ]  │
└──────────────────────────────┘
```

### 11.3 LEGENDAS KARAOKE

Durante a resposta por voz, o balão da personagem exibe **todo o texto do segmento** com a palavra em andamento em ciano e negrito (#00d4ff), e o restante em branco quase opaco. Entre frases, o próximo segmento aparece atenuado (transição contínua, sem apagar a legenda). O balão possui fundo preto translúcido, borda, cantos arredondados e no máximo algumas linhas para não invadir a área da personagem.

```
┌────────────────────────────────┐
│ Esse site tem um problema     │
│ comum. *Vamos* corrigir agora  │   ← palavra atual em destaque
└────────────────────────────────┘
```

### 11.4 NOTIFICAÇÃO DE CAPTURA DE TELA (`CaptureNotification`)

Ao ler a tela, um pop-up aparece no canto superior esquerdo com o rótulo "Tela Capturada" e uma prévia em miniatura da imagem. Após três segundos, o pop-up sai com animação de deslizamento para baixo e esmaecimento, e fecha sozinho.

### 11.5 MENU DA BANDEJA DO SISTEMA

O ícone da Áquila permanece na bandeja mesmo com as janelas ocultas e oferece: Mostrar/Esconder; Modo só texto; Modo chat (F3); Iniciar com o sistema (autostart); atalho de visibilidade; e Sair. Clicar duas vezes no ícone alterna a visibilidade da janela de chat.

### 11.6 MODOS DE OPERAÇÃO E ATALHOS

| Atalho | Função |
| --- | --- |
| **F4** (segurar) | Push-to-talk: grava a voz e envia como pergunta |
| **F3** | Alterna entre modo chat e modo somente fala |
| Enter (no campo) | Envia o texto digitado |
| Fechar (×) | Oculta a janela e mantém a Áquila ativa na bandeja |

---

## 12 DIAGRAMAS DE ARQUITETURA: CLASSE, UTILIDADE E ESTADO

Os diagramas UML a seguir são apresentados em notação textual compatível com a ferramenta **Mermaid** (que pode ser renderizada em editores Markdown ou convertida em imagem para o documento final).

### 12.1 DIAGRAMA DE CLASSES

```mermaid
classDiagram
    class AquilaChat {
        -worker: AquilaWorker
        -character: CharacterWidget
        -voice: AquilaVoice
        -vision: AquilaVision
        -brain: AquilaBrain
        -stt: AquilaSTT
        -recorder: AudioRecorder
        +send_message()
        +_submit_text(text, spoken)
        +on_text_received(response)
        +on_subtitle_timings(timings, text)
        +on_response_finished(response)
        +_on_ptt_pressed()/_on_ptt_released()
    }
    class AquilaWorker {
        -brain: AquilaBrain
        -vision: AquilaVision
        -voice: AquilaVoice
        +run()
        +stop()
    }
    class HotkeyListener {
        -key: str
        +pressed: Signal
        +released: Signal
        +chat_toggle_pressed: Signal
    }
    class AquilaBrain {
        -vector_db: Chroma
        -embeddings
        +ask(question, screen_context, vision_callback, spoken)
        +index_documents(path)
        +similarity_search(question, k)
    }
    class AquilaVision {
        +capture_screen()
        +get_text_from_screen()
        +get_image_base64()
    }
    class AquilaVoice {
        +speak(text, on_start, cache_path)
        -_save_cache(...)
        -_load_cached(...)
    }
    class AquilaSTT {
        +transcribe(audio, language)
        +_normalize(audio)
    }
    class AudioRecorder {
        +start()/stop()
        +get_audio()
        +rms()
    }
    class CharacterWidget {
        -idle_frames / speak_frames
        -subtitle_label: QLabel
        -_segments: list
        +set_idle()/set_speaking()
        +show_subtitles(timings, text)
        +_update_subtitle()
        +_clamp_to_screen(pos)
    }
    class Segment {
        +text: str
        +timings: list
        +ranges: list
        +start_ms / end_ms
        +offset: int
    }
    AquilaChat o-- AquilaWorker
    AquilaChat o-- CharacterWidget
    AquilaChat o-- AquilaVoice
    AquilaChat o-- AquilaVision
    AquilaChat o-- AquilaBrain
    AquilaChat o-- AquilaSTT
    AquilaChat o-- AudioRecorder
    AquilaChat --> HotkeyListener
    AquilaWorker --> AquilaBrain
    AquilaWorker --> AquilaVoice
    AquilaWorker --> AquilaVision
    AquilaBrain --> ChromaDB : RAG (consulta k=3)
    CharacterWidget "1" *-- "*" Segment : _segments
```

### 12.2 DIAGRAMA DE CASOS DE USO (UTILIDADE)

```mermaid
flowchart TD
    U(["Usuário iniciante"])
    U --> UC1[Fazer pergunta por texto]
    U --> UC2[Fazer pergunta por voz - F4]
    U --> UC3[Ler a tela / contexto visual]
    U --> UC4[Diagnosticar o sistema]
    U --> UC5[Interromper resposta]
    U --> UC6[Arrastar a personagem]
    U --> UC7[Alternar modos - F3]
    U --> UC8[Configurar via bandeja]

    UC1 --> S[Assistente responde\ntexto + voz + legenda]
    UC2 --> S
    UC3 --> S
    UC4 --> S
    S -.-> S1[Busca na documentação - RAG]
    S -.-> S2[Contexto de visão/OCR]
    S -.-> S3[Contexto da janela/versão]
```

### 12.3 DIAGRAMA DE ESTADOS

```mermaid
stateDiagram-v2
    [*] --> Inicializacao
    Inicializacao --> Aguardando : fim do boot

    Aguardando --> Ouvindo : F4 pressionado
    Ouvindo --> Processando : F4 solto (áudio transcrito)
    Processando --> Falando : resposta pronta
    Falando --> Aguardando : fim da fala

    Aguardando --> Processando : pergunta por texto
    Aguardando --> EsperaTransitoria : aviso/mensagem curta
    EsperaTransitoria --> Aguardando : tempo expirado

    Falando --> Aguardando : F4 pressionado (interrupção)
    Aguardando --> [*] : sair da aplicação
```

### 12.4 DIAGRAMA DE SEQUÊNCIA (FLUXO DE UMA PERGUNTA)

```mermaid
sequenceDiagram
    participant U as Usuário
    participant C as AquilaChat
    participant W as AquilaWorker
    participant B as AquilaBrain
    participant V as AquilaVoice
    U->>C: pergunta (texto ou voz)
    C->>W: inicia thread (QThread)
    W->>B: ask(pergunta)
    B->>B: similarity_search(k=3) [ChromaDB]
    B->>B: contexto visual (OCR/BLIP) se necessário
    B->>W: resposta em texto
    W->>C: sinal (texto recebido)
    W->>V: speak(resposta, on_start=timings)
    V-->>C: WordBoundary (tempo de cada palavra)
    C->>C: legendas karaoke sincronizadas
```

---

## 13 CONCLUSÃO

O presente trabalho desenvolveu a **IA Áquila**, um assistente inteligente de suporte ao Windows 11 voltado a usuários iniciantes, fundamentado na técnica de Recuperação Aumentada de Geração. Partindo da engenharia reversa de requisitos sobre o protótipo legado e sobre os fluxos reais de suporte, foi possível especificar um conjunto de requisitos funcionais e não funcionais com rastreabilidade direta às evidências coletadas, evitando a definição arbitrária de funcionalidades.

A implementação consolidou os objetivos propostos: um pipeline RAG sobre a documentação oficial da Microsoft (coleta, limpeza, divisão em trechos, vetorização e busca semântica no ChromaDB); uma interface conversacional flutuante em Python/PyQt6; um módulo de análise visual da tela (OCR e descrição de imagem); e a interação multimodal — texto, voz (push-to-talk) e síntese de voz com legendas sincronizadas palavra a palavra. A personagem animada, com barreiras de tela e arrasto livre, aproxima a solução do usuário leigo e reduz a barreira de acesso ao suporte, atendendo ao caráter de alfabetização digital do projeto.

Como contribuições técnicas, destacam-se o alinhamento tolerante de tempos do TTS ao texto (que preserva a legenda mesmo quando o sintetizador fala palavras fora do texto ou fora de ordem), o ganho automático de áudio para microfones de sinal fraco e o agente de linguagem configurado para responder diretamente, sem executar comandos por iniciativa própria — reforçando usabilidade e segurança.

Foram identificadas limitações que abrem espaço para trabalhos futuros: a dependência de conectividade para o reconhecimento de fala e para o motor de linguagem poderia ser superada com modelos locais em hardware adequado; a base de conhecimento pode ser ampliada e atualizada periodicamente; e devem ser conduzidos testes formais de usabilidade com o público-alvo, seguindo métricas consolidadas de Interação Humano-Computador. A possibilidade de personalização da personagem, suporte a mais idiomas e recuperação (undo) de ações também são evoluções naturais.

Por fim, a avaliação preliminar indicou que a abordagem de assistente residente, com respostas fundamentadas em documentação oficial e contexto visual da tela, é capaz de tornar o aprendizado operacional do Windows 11 mais autônomo e acessível, confirmando a viabilidade técnica e o potencial da solução como ferramenta de inclusão digital.

---

## REFERÊNCIAS

- GOODFELLOW, I.; BENGIO, Y.; COURVILLE, A. **Deep Learning**. Cambridge: MIT Press, 2016.
- JURAFSKY, D.; MARTIN, J. H. **Speech and Language Processing**. 2023.
- KRUCHTEN, P. **Architectural Blueprints — The “4+1” View Model of Software Architecture**. IEEE Software, v. 12, n. 6, p. 42–50, 1995.
- LEWIS, P. et al. **Retrieval-augmented generation for knowledge-intensive nlp tasks**. In: Advances in Neural Information Processing Systems, 2020.
- Microsoft. **Documentação oficial do Windows 11**. 2026.
- PRESSMAN, R. S. **Engenharia de Software: uma abordagem profissional**. 8. ed. Porto Alegre: AMGH, 2016.
- RUSSELL, S. J.; NORVIG, P. **Inteligência Artificial: uma abordagem moderna**. 4. ed. Rio de Janeiro: LTC, 2021.
- SOMMERVILLE, I. **Engenharia de Software**. 10. ed. São Paulo: Pearson, 2018.
- VASWANI, A. et al. **Attention is all you need**. In: Advances in Neural Information Processing Systems, 2017.
