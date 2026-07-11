# IndicBridge: A Context-Aware Multimodal Neural Machine Translation Framework for Indian Regional Languages Using IndicTrans2

## AUTHORS

Author 1 Name
Department
Institution
City, Country
Email

Author 2 Name
Department
Institution
City, Country
Email

Author 3 Name
Department
Institution
City, Country
Email

Author 4 Name
Department
Institution
City, Country
Email

---

## ABSTRACT

India's linguistic landscape spans more than twenty scheduled languages and a much larger number of dialects, a diversity that continues to constrain equitable access to digital services for speakers of regional languages. Machine translation systems capable of bridging English and Indian languages have improved substantially with the introduction of Transformer-based neural architectures, yet most publicly available systems remain narrowly scoped to a single input modality, typically plain text, and offer limited visibility into their own operational reliability. This restricts their applicability in realistic settings where information arrives as speech, scanned documents, or images rather than typed text, and where sustained inference load can expose latent failure modes in third-party inference libraries. This paper presents IndicBridge, a multimodal translation framework that integrates the pretrained IndicTrans2 neural machine translation models released by AI4Bharat into a unified, modular service architecture. IndicBridge accepts text, speech, document, and image inputs and routes each through a common translation core, augmented by automatic source-language detection, model-direction selection across English-to-Indic, Indic-to-English, and Indic-to-Indic pathways, and dedicated speech-to-text and text-to-speech components. The system is organized as a layered architecture comprising a React and TypeScript presentation layer, a FastAPI service layer, and an inference layer that wraps IndicTrans2, Whisper, Meta MMS-TTS, and EasyOCR. Particular emphasis is placed on inference reliability: the framework introduces process-isolated execution for a third-party postprocessing dependency, pipeline-level locking around shared processor state, and bounded-timeout recovery, validated through a controlled stress test comprising one hundred sequential real-inference translation requests with zero translation failures, zero timeout failures, and bounded resource consumption. The principal contribution is not the translation model itself but the systematic integration, orchestration, and reliability engineering required to operate multilingual, multimodal Indic translation as a dependable service.

**Keywords** — Neural Machine Translation, Indian Regional Languages, Multimodal Translation, IndicTrans2, Transformer Architecture, Speech Translation, Optical Character Recognition, Low-Resource Languages

---

## I. INTRODUCTION

### A. Linguistic Diversity and Digital Communication in India

India recognizes twenty-two scheduled languages under its Constitution, in addition to hundreds of other languages and dialects spoken across its states and union territories, written in a variety of scripts including Devanagari, Tamil, Telugu, Kannada, Malayalam, Bengali, Gujarati, Gurmukhi, and Odia, among others. As government services, healthcare information, education platforms, and commerce increasingly move online, the ability of citizens to interact with digital systems in their own language has become a practical determinant of accessibility rather than a purely academic concern. A substantial proportion of India's population is more comfortable communicating in a regional language than in English, and information that exists only in English or only in one regional language remains effectively unreachable to large segments of the population. This asymmetry motivates continued research into machine translation systems that specifically target Indian languages, many of which are considered low-resource in the machine translation literature relative to high-resource pairs such as English-French or English-German, owing to comparatively limited parallel corpora and standardized evaluation benchmarks.

### B. Evolution of Machine Translation

Machine translation has progressed through several distinct methodological eras. Early rule-based systems relied on hand-crafted grammars and bilingual dictionaries, requiring extensive linguistic engineering for each language pair and generalizing poorly to unseen constructions. Statistical machine translation subsequently introduced probabilistic models learned from parallel corpora, improving fluency and coverage but remaining constrained by the quality and size of available bilingual data and by the difficulty of modeling long-range dependencies. The advent of neural machine translation, built initially on recurrent encoder-decoder architectures and later on attention-based Transformer models, substantially advanced translation quality by learning continuous representations of source and target sequences directly from data. A more detailed treatment of this progression, together with supporting citations, is provided in Section II.

### C. Problem Statement

Despite these advances, deploying Indic-language translation in practice surfaces problems that are not fully addressed by the translation model alone. First, Indic scripts exhibit considerable orthographic and morphological diversity, and correct handling of tokenization, transliteration, and script-specific postprocessing is essential to producing usable output. Second, real-world information is rarely confined to typed text: users may need to translate spoken utterances, photographs of signage or printed material, or structured documents such as PDF and DOCX files, each of which demands a distinct extraction step before translation can occur. Third, when a translation model or an auxiliary library is embedded inside a long-running service, transient or rare internal failures can, if not explicitly contained, degrade the availability of the entire system over time rather than affecting only the individual request that triggered them. Finally, translation capabilities intended for Indian languages are frequently distributed across disconnected tools, one for text, another for speech, another for document conversion, which fragments the user experience and complicates integration into a single application.

### D. Research Motivation

These observations motivate the development of a unified framework in which a single, well-tested translation core is reused consistently across every input modality, rather than re-implemented or substituted per modality. Consolidating text, speech, image, and document translation behind one service also creates a natural point at which cross-cutting concerns, including language detection, caching, analytics, and failure handling, can be engineered once and inherited by every workflow, instead of being duplicated inconsistently across separate tools.

### E. Research Objectives

The research and engineering objectives pursued in this work are as follows:

1. Integrate the pretrained IndicTrans2 model family for multilingual translation among English and ten Indian languages, without retraining or fine-tuning the underlying weights.
2. Support multiple input modalities, namely text, speech, document, and image, through a shared translation core.
3. Provide automatic source-language detection to reduce the burden of manual language selection on the end user.
4. Support direct Indic-to-Indic translation using a dedicated model direction, rather than pivoting every regional-language pair through English.
5. Design a modular, layered service architecture that separates presentation, API orchestration, translation inference, and infrastructure concerns.
6. Analyze the runtime performance characteristics of the translation pipeline, including latency and caching behavior, through an integrated benchmarking module.
7. Improve the operational reliability of translation inference by identifying and addressing failure modes that arise from long-running, concurrently accessed inference processes.

### F. Main Contributions

It is important to state precisely what this work contributes, and what it does not. IndicBridge does not propose a new Transformer variant, does not train or fine-tune IndicTrans2, and does not introduce a new parallel corpus. The contributions of this work are engineering and systems-oriented, situated in the integration and operationalization of an existing pretrained model family, and are summarized as follows:

- A unified multimodal translation architecture in which text, speech, document, and image translation workflows converge on a single shared inference core, rather than maintaining separate, duplicated translation logic per modality.
- An end-to-end pipeline integration connecting automatic speech recognition (Whisper), neural machine translation (IndicTrans2), and neural text-to-speech synthesis (Meta MMS-TTS) into a single speech-translation workflow, and connecting optical character recognition (EasyOCR) with the same translation core for image-based translation.
- A model-direction routing mechanism that selects among English-to-Indic, Indic-to-English, and Indic-to-Indic pretrained models based on the requested language pair, avoiding unnecessary pivot translations for direct regional-language pairs.
- A reliability architecture for the inference pipeline, including process-based isolation of an identified unsafe third-party postprocessing operation, pipeline-level locking to prevent concurrent corruption of shared processor state, and bounded-timeout recovery with guaranteed cleanup of failed workers.
- An operational evaluation of this reliability architecture under sustained, real-inference load, including a controlled stress test and concurrent-request testing, reporting measured thread counts, process counts, and success rates rather than assumed behavior.
- A modular service architecture, comprising independently addressable translation, speech, vision, document, analytics, and benchmarking services behind a common API layer, intended to be extensible to further modalities or languages without restructuring the core translation logic.

The remainder of this paper is organized as follows. Section II reviews related work in rule-based, statistical, and neural machine translation, with particular attention to Transformer architectures, multilingual translation, and prior research targeting Indian languages, and situates IndicBridge relative to this body of work. Section III formalizes the multilingual translation problem addressed by the system and specifies its functional and non-functional requirements, together with the supported language scope. Section IV presents the proposed IndicBridge framework, including its layered architecture, translation-direction routing mechanism, and functional modules. The methodology, implementation details, experimental evaluation, and concluding discussion are presented in the second part of this paper.

---

## II. RELATED WORK AND LITERATURE REVIEW

### A. Rule-Based Machine Translation

The earliest machine translation systems relied on manually engineered transfer rules, bilingual dictionaries, and morphological analyzers to convert source-language structures into target-language structures. These rule-based systems could achieve reasonable accuracy within narrowly scoped domains but required substantial linguistic engineering effort for each new language pair and generalized poorly to constructions not anticipated by their rule sets, a limitation that proved especially acute for morphologically rich Indian languages.

### B. Statistical Machine Translation

Statistical machine translation reframed translation as a probabilistic estimation problem, learning alignment and phrase-translation probabilities from parallel corpora rather than encoding linguistic rules by hand. Brown et al. introduced the foundational statistical models of translation that underpinned this era [1]. While statistical approaches reduced the manual engineering burden relative to rule-based systems, their reliance on phrase-level statistics limited their ability to model long-range syntactic dependencies, and their translation quality remained closely tied to the volume of parallel data available, a persistent constraint for Indian language pairs.

### C. Neural Machine Translation

Neural machine translation replaced discrete phrase tables with continuous vector representations learned end-to-end by neural networks. Sutskever et al. demonstrated that sequence-to-sequence learning with recurrent neural networks could map a variable-length source sequence to a variable-length target sequence using an encoder-decoder architecture [2]. This formulation allowed the network to learn translation directly from parallel data without hand-specified alignment rules, and it established the encoder-decoder pattern that subsequent neural architectures, including Transformer-based models, continue to follow.

### D. Attention Mechanisms

Early encoder-decoder models compressed an entire source sentence into a single fixed-length vector, which constrained performance on longer sequences. Bahdanau et al. addressed this limitation by introducing an attention mechanism that allows the decoder to selectively attend to different positions of the source sequence at each decoding step, jointly learning to align and translate rather than relying on a single bottleneck representation [3]. Attention substantially improved translation quality on longer sentences and became a foundational component of subsequent architectures.

### E. Transformer Architecture

Vaswani et al. introduced the Transformer architecture, which dispenses with recurrence entirely and relies solely on self-attention and feed-forward layers to model dependencies between input and output tokens [4]. By enabling substantially greater parallelization during training and improving the modeling of long-range dependencies, the Transformer became the dominant architecture for neural machine translation and forms the architectural basis of the IndicTrans2 models integrated in this work.

### F. Multilingual Neural Machine Translation

Subsequent research extended neural machine translation from bilingual models to multilingual models capable of translating among many languages within a single network. Johnson et al. demonstrated that a single sequence-to-sequence model, conditioned on a target-language token, could perform translation across multiple language pairs, including limited zero-shot translation between pairs not explicitly observed during training [5]. This line of work established that shared multilingual representations could improve translation quality for lower-resource languages by allowing them to benefit from data available for related or higher-resource languages, a principle directly relevant to Indian language translation, where individual regional languages often have comparatively little parallel data on their own.

### G. Indian Language Translation Research

AI4Bharat has produced a sustained body of work targeting machine translation for Indian languages specifically. Ramesh et al. introduced Samanantar, described as the largest publicly available parallel corpus for Indic languages at the time of its release, addressing the parallel-data scarcity that constrains statistical and neural approaches alike for these languages [6]. Building on this data effort, AI4Bharat subsequently released the IndicTrans2 model family, a set of Transformer-based translation models covering English and twenty-two scheduled Indian languages, including dedicated English-to-Indic, Indic-to-English, and Indic-to-Indic model directions, along with an accompanying toolkit for script-aware preprocessing and postprocessing of Indic text [7]. IndicBridge integrates these pretrained IndicTrans2 models directly, rather than training new translation models, and adopts the same three-direction routing structure exposed by the model release.

### H. Speech Translation

Speech translation systems combine automatic speech recognition with machine translation, either as a cascaded pipeline or as an end-to-end model. Radford et al. introduced Whisper, a Transformer-based automatic speech recognition model trained on a large and diverse corpus of multilingual and multitask supervised audio data, demonstrating robust transcription performance across many languages without requiring dataset-specific fine-tuning [8]. IndicBridge adopts a cascaded architecture in which Whisper performs transcription, IndicTrans2 performs translation of the transcribed text, and a separate text-to-speech model synthesizes the translated audio, rather than training a joint speech-translation model.

### I. OCR-Assisted Translation

Optical character recognition provides a mechanism for extracting textual content from images, enabling translation of information that exists only as printed or handwritten text within a photograph or scanned document, rather than as machine-readable text. Systems that combine OCR with machine translation typically treat OCR as an independent preprocessing stage that produces a text sequence subsequently passed, unmodified, to the translation model, an architecture that IndicBridge follows using the EasyOCR engine, while explicitly reporting the OCR engine's own confidence score alongside the translated output so that recognition uncertainty remains visible to the end user rather than being silently absorbed into the translation step.

### J. Existing Translation Platforms and Frameworks

A number of translation platforms, both commercial and open-source, provide multilingual translation through web or API interfaces, and some Indian-language-focused efforts additionally expose speech or document translation capabilities. Publicly documented performance figures for these systems are generally reported by their respective providers under evaluation conditions that are not directly reproducible or comparable across systems, and this paper accordingly does not restate or compare against specific proprietary benchmark figures; where a live comparison against an external translation API is relevant, it is discussed in this work strictly as a benchmarking capability of the framework rather than as a claimed quality result. What is more consistently observable in publicly documented systems is architectural: translation, speech, and document conversion capabilities are frequently offered as separate products or separate API surfaces rather than as a single integrated pipeline sharing one translation core.

### K. Research Gap

The literature reviewed above establishes two relatively distinct concerns. One body of work, exemplified by IndicTrans2 and Samanantar, focuses on the translation model and its training data, addressing the modeling and data-scarcity challenges intrinsic to Indian languages. A separate, comparatively sparse body of practice concerns how such a model is operated as a dependable, multimodal service once training is complete, an engineering question that receives markedly less attention in the research literature than model architecture or training data curation. Existing systems, whether research prototypes or deployed products, tend to address a single modality at a time, typically text, and rarely document the operational reliability of the inference pipeline under sustained or concurrent load, particularly when that pipeline depends on third-party libraries whose internal failure modes are not otherwise characterized. IndicBridge addresses this gap by investigating the integration and operational engineering required to expose a single pretrained multilingual translation core through text, speech, image, and document interfaces within one framework, and by explicitly characterizing and addressing a reliability defect discovered in the inference pipeline's handling of a third-party postprocessing dependency, validating the resulting design through controlled stress and concurrency testing rather than through translation-quality metrics alone.

---

### TABLE I
### COMPARATIVE ANALYSIS OF RELATED TRANSLATION APPROACHES

| Approach / System | Translation Paradigm | Indic Language Focus | Text | Speech | OCR | Documents | Operational Analytics |
|---|---|---|:---:|:---:|:---:|:---:|:---:|
| Rule-Based MT [systems predating statistical MT] | Rule-based transfer | Limited | Yes | No | No | No | No |
| Statistical MT (Brown et al. [1]) | Phrase/word alignment statistics | General-purpose | Yes | No | No | No | No |
| Seq2Seq NMT (Sutskever et al. [2]) | Recurrent encoder-decoder | General-purpose | Yes | No | No | No | No |
| Attention-based NMT (Bahdanau et al. [3]) | Attention-augmented encoder-decoder | General-purpose | Yes | No | No | No | No |
| Transformer NMT (Vaswani et al. [4]) | Self-attention encoder-decoder | General-purpose | Yes | No | No | No | No |
| Multilingual NMT (Johnson et al. [5]) | Shared multilingual encoder-decoder | Multilingual, general-purpose | Yes | No | No | No | No |
| IndicTrans2 / AI4Bharat [7] | Transformer NMT, Indic-specialized | Indian languages (22 scheduled) | Yes | No | No | No | No |
| Whisper [8] (speech recognition only) | Transformer speech-to-text | Multilingual, general-purpose | N/A | Transcription only | No | No | No |
| **IndicBridge (this work)** | Transformer NMT (IndicTrans2), integrated multimodal pipeline | Indian languages (10) + English | Yes | Yes | Yes | Yes | Yes |

The comparison in Table I is organized along architectural and functional-coverage dimensions rather than translation-quality metrics, since the cited works report quality under differing datasets and evaluation protocols that are not directly commensurable. The table illustrates that the models and architectures reviewed in Sections II-B through II-G are predominantly evaluated and deployed as single-modality, text-based translation components. IndicTrans2 itself, which forms the translation core of IndicBridge, is similarly a text-to-text model without native speech, OCR, or document interfaces. Whisper, positioned separately in the table, contributes automatic speech recognition rather than translation. IndicBridge does not compete with these works at the level of the translation model; rather, it occupies the row that the reviewed literature leaves largely unaddressed, namely the integration of an existing multilingual NMT model into a single framework spanning text, speech, image, and document modalities, combined with runtime analytics and benchmarking of the resulting pipeline.

---

## III. SYSTEM REQUIREMENTS AND PROBLEM FORMULATION

### A. Problem Definition

The core translation task addressed by IndicBridge is formalized as follows. Let *x* denote a source-language token sequence, let *L_s* denote the source language, and let *L_t* denote the target language. The objective of the translation model is to produce a target-language sequence *y* that maximizes the conditional probability of *y* given the source sequence and the specified source and target languages:

  y* = argmax_y P(y | x, L_s, L_t)

In IndicBridge, this conditional distribution is not learned anew; it is realized by one of three pretrained IndicTrans2 models, selected according to the (*L_s*, *L_t*) pair, as described in Section IV-C. When *L_s* is not supplied by the user, the system first estimates it via an automatic language-detection step, after which the same formulation applies using the detected language in place of a user-specified *L_s*. For non-textual modalities, *x* is not the raw input but a text sequence derived from it: for speech input, *x* is the transcription produced by an automatic speech recognition model; for image input, *x* is the text extracted by an optical character recognition engine; for document input, *x* is text extracted from the document's paragraph or page structure. In every case, the derived sequence *x* is subsequently translated using the same underlying formulation, so that the multimodal front end of the system converges on a single, shared text-translation objective.

### B. Functional Requirements

The functional requirements derived from this problem definition are as follows: the system shall accept plain-text input for direct translation; the system shall accept audio input and produce both a transcription and a translated, synthesized speech output; the system shall accept image input containing printed or rendered text and produce both the extracted text and its translation; the system shall accept document input in PDF, DOCX, or plain-text form and produce a translated document preserving paragraph structure; the system shall support automatic detection of the source language when the source language is not explicitly specified; the system shall report translation-related runtime metrics, including request counts, cache behavior, and per-direction usage, through an analytics interface; and the system shall provide a benchmarking interface capable of measuring inference latency across supported language pairs.

### C. Non-Functional Requirements

Beyond functional coverage, the system is required to satisfy several non-functional properties that determine its suitability for sustained operation. Reliability requires that a failure or unexpected delay within a single translation request, including failures originating in third-party inference libraries, must not degrade the availability of subsequent, unrelated requests. Modularity requires that each modality-specific capability, namely speech, OCR, and document translation, be implemented as an independently addressable service that depends on, but does not duplicate, the shared translation core. Bounded failure handling requires that every inference operation be subject to an explicit timeout and a defined recovery procedure, rather than being permitted to block indefinitely. Responsiveness requires that system health and status information remain available even while translation inference is in progress or recovering from a fault. Extensibility requires that additional languages or modalities be addable without restructuring the translation core or its routing logic. Correct Unicode and script handling is required throughout the pipeline, given the range of Brahmic and other scripts used by the supported languages. Finally, API interoperability requires that all functionality be exposed through a documented, versioned REST interface suitable for consumption by the bundled web client or by third-party integrations.

### D. Supported Language Scope

IndicBridge supports translation among English and ten Indian regional languages, drawn from the language registry defined in the system's domain layer. Each language is associated with both an ISO-style two-letter code used throughout the application and API, and a FLORES-200 script-tagged code used when interfacing with the IndicTrans2 tokenizer and model, as specified by the underlying model release. The complete supported language scope is listed in Table II.

### TABLE II
### SUPPORTED LANGUAGES AND LANGUAGE CODES

| Language | Application Code | FLORES-200 Code | Script |
|---|:---:|:---:|---|
| English | en | eng_Latn | Latin |
| Hindi | hi | hin_Deva | Devanagari |
| Tamil | ta | tam_Taml | Tamil |
| Telugu | te | tel_Telu | Telugu |
| Kannada | kn | kan_Knda | Kannada |
| Malayalam | ml | mal_Mlym | Malayalam |
| Bengali | bn | ben_Beng | Bengali |
| Marathi | mr | mar_Deva | Devanagari |
| Gujarati | gu | guj_Gujr | Gujarati |
| Punjabi | pa | pan_Guru | Gurmukhi |
| Odia | or | ory_Orya | Odia |

As Table II indicates, the supported languages span seven distinct Brahmic scripts in addition to the Latin script used for English, and two languages, Hindi and Marathi, share the Devanagari script while remaining linguistically distinct. This diversity directly motivates the script-aware preprocessing and postprocessing stage discussed in Section IV, since correct tokenization, normalization, and detokenization cannot be handled by a single script-agnostic procedure.

---

## IV. PROPOSED INDICBRIDGE FRAMEWORK

### A. Framework Overview

IndicBridge is organized as a service-oriented application in which a single translation core is shared across every supported input modality. A user interacts with a React and TypeScript web client, which communicates with a FastAPI backend over a versioned REST API. The backend exposes independent route groups for text translation, speech translation, image translation, document translation, translation analytics, and performance benchmarking, all of which ultimately invoke the same translation service rather than maintaining separate translation logic per modality. This design reflects the framework's central premise, introduced in Section I, that the engineering value of the system lies in consistent reuse of one inference core across heterogeneous input types, rather than in the translation model itself.

### B. Layered Architecture

The backend is organized into distinct architectural layers. The presentation layer, implemented in React with TypeScript and Tailwind CSS, provides page-level workflows for translation, speech, OCR, documents, analytics, benchmarking, history, and settings, communicating with the backend exclusively through a typed service layer that maps API responses onto internal application types. The API layer, implemented with FastAPI, exposes versioned REST endpoints, applies rate limiting and structured request logging as cross-cutting middleware, and translates internal domain exceptions into appropriate HTTP responses. Beneath the API layer, an application and service orchestration layer coordinates the modality-specific workflows, for example sequencing transcription, translation, and speech synthesis for a single speech-translation request. The translation engine layer encapsulates the IndicTrans2 model loader, the language-detection component, the translation cache, and the inference pipeline described in Section IV-C. Adjacent to the translation engine, dedicated multimodal service modules wrap Whisper for speech recognition, Meta MMS-TTS for speech synthesis, and EasyOCR for text extraction from images, each of which produces or consumes plain text so that all modalities converge on the same translation core. Finally, an infrastructure and persistence layer manages configuration, structured logging, a MongoDB-backed connection for system status reporting, and on-disk caching of downloaded model weights, keeping cross-cutting technical concerns out of the domain and translation logic.

### C. Translation Direction Routing

A central architectural decision in IndicBridge concerns how a requested (*L_s*, *L_t*) language pair is mapped onto one of the three pretrained IndicTrans2 model directions released by AI4Bharat: English-to-Indic, Indic-to-English, and Indic-to-Indic. Rather than pivoting every regional-language-to-regional-language request through English, which would compound translation error across two inference passes, IndicBridge routes a request directly to the Indic-to-Indic model whenever neither the source nor the target language is English, reserving the English-to-Indic and Indic-to-English models for requests in which English is, respectively, the source or the target language. This routing decision is made deterministically from the requested language pair prior to model invocation, and each of the three model directions is loaded lazily as a singleton on first use and subsequently reused across requests, avoiding repeated model loading while also avoiding the memory cost of loading all three directions before they are needed.

### D. Functional Modules

1) *Text Translation:* The text-translation module accepts a source string together with either an explicit source language or a request for automatic detection, applies script-aware preprocessing, invokes the appropriately routed IndicTrans2 model, and returns the translated text together with metadata including the resolved translation direction, cache status, and processing time.

2) *Speech Translation:* The speech-translation module accepts an audio file, produces a transcription using Whisper, passes the transcribed text through the same text-translation pathway described above, and synthesizes the translated text into speech using Meta MMS-TTS, returning the transcription, the translated text, and the synthesized audio in a single response.

3) *OCR Translation:* The OCR-translation module accepts an image file, extracts text using EasyOCR together with the engine's own confidence score, and passes the extracted text through the shared text-translation pathway, returning the extracted text, its OCR confidence, and its translation.

4) *Document Translation:* The document-translation module accepts a PDF, DOCX, or plain-text file, extracts its textual content while preserving paragraph structure, translates each extracted segment through the shared translation pathway, and reconstructs a translated document in the original format.

5) *Analytics:* The analytics module records translation events, including language pairs, cache-hit status, latency, and error occurrences, and exposes aggregate usage statistics through a dedicated endpoint consumed by the web client's analytics dashboard.

6) *Benchmarking:* The benchmarking module measures inference latency across selected language pairs using the framework's own translation pathway, and additionally supports an optional, explicitly separate comparison invocation against an external translation API for reference purposes; this capability is presented here strictly as a measurement instrument that the framework provides, and any specific comparative figures obtained from it are reserved for the evaluation presented in the second part of this paper.

---

**Fig. 1.** Overall architecture of the IndicBridge multimodal neural machine translation framework.

```mermaid
flowchart TB
    U["User"] --> FE["React + TypeScript Frontend"]
    FE --> API["FastAPI REST API Layer"]

    API --> TXT["Text Translation Service"]
    API --> SPCH["Speech Pipeline Service"]
    API --> OCR["OCR Pipeline Service"]
    API --> DOC["Document Pipeline Service"]
    API --> ANLY["Analytics Service"]
    API --> BENCH["Benchmark Service"]

    SPCH --> ASR["Whisper Speech Recognition"]
    ASR --> CORE
    SPCH --> TTS["Meta MMS-TTS Synthesis"]

    OCR --> OCRENG["EasyOCR Text Extraction"]
    OCRENG --> CORE

    DOC --> DOCEXT["Document Text Extraction (PDF / DOCX / TXT)"]
    DOCEXT --> CORE

    TXT --> CORE["Translation Core"]

    subgraph CORE["Translation Core"]
        direction TB
        LD["Language Detection"] --> PRE["Preprocessing"]
        PRE --> ROUTER["Model Direction Router"]
        ROUTER --> M1["IndicTrans2: English to Indic"]
        ROUTER --> M2["IndicTrans2: Indic to English"]
        ROUTER --> M3["IndicTrans2: Indic to Indic"]
        M1 --> POST["Postprocessing"]
        M2 --> POST
        M3 --> POST
    end

    POST --> OUT["Translated Output"]
    TTS --> OUT

    CORE <--> TCACHE["Translation Cache"]
    ROUTER <--> MCACHE["Model Weight Cache (Disk)"]
    ANLY <--> DB["MongoDB (Status and Analytics Persistence)"]
    BENCH --> CORE

    OUT --> API
    API --> FE
    FE --> U
```

Figure 1 depicts the complete request path from the end user through the presentation and API layers to the shared translation core and back. The web client, positioned at the top of the diagram, issues requests to the FastAPI layer, which dispatches each request to the service corresponding to its modality: text, speech, OCR, document, analytics, or benchmarking. The speech, OCR, and document services each perform a modality-specific extraction step, Whisper transcription, EasyOCR recognition, or document text extraction respectively, before handing the resulting text to the translation core, illustrating the convergence of all modalities onto a single inference pathway described in Section IV-A. Within the translation core, language detection, preprocessing, direction-based model routing, and postprocessing are shown as sequential stages, with the router selecting among the three IndicTrans2 model directions introduced in Section IV-C. The translation cache and the on-disk model weight cache are shown as auxiliary components accessed by the core and the router respectively, while MongoDB is shown supporting analytics and system-status persistence rather than the translation path itself. The speech pipeline additionally returns to Meta MMS-TTS after translation to produce synthesized audio, after which both textual and audio outputs are returned through the API layer to the client.

---

**Fig. 2.** Core translation workflow and inference pipeline.

```mermaid
flowchart TD
    A["Text Input"] --> B["Input Validation"]
    B --> C{"Source Language Specified?"}
    C -- "No: Auto-Detect" --> D["Source Language Detection"]
    C -- "Yes: User-Selected" --> E["Use Specified Source Language"]
    D --> F["Unicode Normalization"]
    E --> F
    F --> G["Text Preprocessing (Script-Aware)"]
    G --> H["Translation Direction Selection"]
    H --> I{"Cached Translation Available?"}
    I -- "Cache Hit" --> J["Retrieve Cached Translation"]
    I -- "Cache Miss" --> K["IndicTrans2 Model Inference"]
    K --> L["Safe Postprocessing"]
    L --> M["Update Translation Cache"]
    J --> N["Translated Output"]
    M --> N
```

Figure 2 details the internal control flow of a single text-translation request, which, as established in Section IV-A, is the pathway ultimately reached by every modality after its respective extraction step. Following input validation, the workflow determines the source language either through the automatic language-detection component or from an explicit user selection, after which the resolved text undergoes Unicode normalization and script-aware preprocessing appropriate to the languages involved. The translation-direction selection stage then determines which of the three IndicTrans2 model directions applies to the requested language pair, following the routing logic described in Section IV-C. Before invoking the model, the pipeline checks the translation cache for an existing entry matching the source text, source language, and target language; on a cache hit, the previously computed translation is returned directly, while on a cache miss, the model performs inference, after which the raw model output passes through a postprocessing stage before the resulting translation is written back into the cache and returned as the final output. The distinction between cache-hit and cache-miss paths shown in Fig. 2 is significant to the reliability discussion in the second part of this paper, since only the cache-miss path invokes the model and its associated third-party postprocessing dependency, and it is specifically this path that is the subject of the process-isolation and pipeline-locking mechanisms introduced in the reliability architecture.

---

**END OF IEEE PAPER — PART 1**

---

### Internal Continuity Note (not part of the paper)

- Last citation number used: **[8]** (Radford et al., Whisper)
- Table numbers used: **Table I** (Comparative Analysis of Related Translation Approaches), **Table II** (Supported Languages and Language Codes)
- Figure numbers used: **Fig. 1** (Overall Architecture), **Fig. 2** (Core Translation Workflow)
- Exact next section heading: **V. METHODOLOGY AND IMPLEMENTATION**
