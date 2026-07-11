# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\Users\Kushal Mandal\Desktop\IndicBridge\docs\paper_build")
from reportlab.platypus import Paragraph, Spacer, KeepTogether, Table, TableStyle
from reportlab.lib import colors
from ieee_engine import (
    build_doc, styles, heading, equation_row, ieee_table, FrameBreak,
    NextPageTemplate, PageBreak, COL_W,
)
import figures

OUT = r"C:\Users\Kushal Mandal\Desktop\IndicBridge\docs\paper_build\IndicBridge_IEEE_Research_Paper.pdf"

S = []  # story


def add(*flowables):
    S.extend(flowables)


def para(t, style="body"):
    return Paragraph(t, styles[style])


def algo_box(title, lines):
    title_p = Paragraph(title, styles["algo_title"])
    body_lines = [Paragraph(l.replace(" ", "&nbsp;", 0), styles["algo_line"]) for l in lines]
    inner = Table([[title_p]] + [[bl] for bl in body_lines], colWidths=[COL_W - 12])
    inner.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, colors.black),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("BACKGROUND", (0, 0), (0, 0), colors.Color(0.90, 0.90, 0.90)),
    ]))
    return KeepTogether([Spacer(1, 4), inner, Spacer(1, 4)])


# =====================================================================
# TITLE / AUTHORS / ABSTRACT / KEYWORDS  (header frame, page 1)
# =====================================================================

add(Paragraph(
    "IndicBridge: A Context-Aware Multimodal Neural Machine Translation "
    "Framework for Indian Regional Languages Using IndicTrans2",
    styles["title"]))

author_block = """
Author 1 Name — Department — Institution — City, Country — Email<br/>
Author 2 Name — Department — Institution — City, Country — Email<br/>
Author 3 Name — Department — Institution — City, Country — Email<br/>
Author 4 Name — Department — Institution — City, Country — Email
"""
add(Paragraph(author_block, styles["author"]))
add(FrameBreak())
add(NextPageTemplate("TwoCol"))

abstract_text = (
    "<b>Abstract</b>—India's linguistic landscape spans more than twenty scheduled languages and a much larger "
    "number of dialects, a diversity that continues to constrain equitable access to digital services for speakers "
    "of regional languages. Machine translation systems capable of bridging English and Indian languages have "
    "improved substantially with the introduction of Transformer-based neural architectures, yet most publicly "
    "available systems remain narrowly scoped to a single input modality, typically plain text, and offer limited "
    "visibility into their own operational reliability. This restricts their applicability in realistic settings "
    "where information arrives as speech, scanned documents, or images rather than typed text, and where sustained "
    "inference load can expose latent failure modes in third-party inference libraries. This paper presents "
    "IndicBridge, a multimodal translation framework that integrates the pretrained IndicTrans2 neural machine "
    "translation models released by AI4Bharat into a unified, modular service architecture. IndicBridge accepts "
    "text, speech, document, and image inputs and routes each through a common translation core, augmented by "
    "automatic source-language detection, model-direction selection across English-to-Indic, Indic-to-English, and "
    "Indic-to-Indic pathways, and dedicated speech-to-text and text-to-speech components. The system is organized "
    "as a layered architecture comprising a React and TypeScript presentation layer, a FastAPI service layer, and "
    "an inference layer that wraps IndicTrans2, Whisper, Meta MMS-TTS, and EasyOCR. Particular emphasis is placed "
    "on inference reliability: the framework introduces process-isolated execution for a third-party postprocessing "
    "dependency, pipeline-level locking around shared processor state, and bounded-timeout recovery, validated "
    "through a controlled stress test comprising one hundred sequential real-inference translation requests with "
    "zero translation failures, zero timeout failures, and bounded resource consumption. The principal contribution "
    "is not the translation model itself but the systematic integration, orchestration, and reliability engineering "
    "required to operate multilingual, multimodal Indic translation as a dependable service."
)
add(para(abstract_text, "body_noindent"))

keywords_text = (
    "<b><i>Index Terms</i></b>—Neural Machine Translation, Indian Regional Languages, Multimodal Translation, "
    "IndicTrans2, Transformer Architecture, Speech Translation, Optical Character Recognition, Low-Resource Languages"
)
add(para(keywords_text, "kw"))

# =====================================================================
# I. INTRODUCTION
# =====================================================================

add(heading("I. INTRODUCTION"))

add(para('<b><i>A. Linguistic Diversity and Digital Communication in India</i></b>', "h2"))
add(para(
    "India recognizes twenty-two scheduled languages under its Constitution, in addition to hundreds of other "
    "languages and dialects spoken across its states and union territories, written in a variety of scripts "
    "including Devanagari, Tamil, Telugu, Kannada, Malayalam, Bengali, Gujarati, Gurmukhi, and Odia, among others. "
    "As government services, healthcare information, education platforms, and commerce increasingly move online, "
    "the ability of citizens to interact with digital systems in their own language has become a practical "
    "determinant of accessibility rather than a purely academic concern. A substantial proportion of India's "
    "population is more comfortable communicating in a regional language than in English, and information that "
    "exists only in English or only in one regional language remains effectively unreachable to large segments of "
    "the population. This asymmetry motivates continued research into machine translation systems that "
    "specifically target Indian languages, many of which are considered low-resource in the machine translation "
    "literature relative to high-resource pairs such as English-French or English-German, owing to comparatively "
    "limited parallel corpora and standardized evaluation benchmarks."
))

add(para('<b><i>B. Evolution of Machine Translation</i></b>', "h2"))
add(para(
    "Machine translation has progressed through several distinct methodological eras. Early rule-based systems "
    "relied on hand-crafted grammars and bilingual dictionaries, requiring extensive linguistic engineering for "
    "each language pair and generalizing poorly to unseen constructions. Statistical machine translation "
    "subsequently introduced probabilistic models learned from parallel corpora, improving fluency and coverage "
    "but remaining constrained by the quality and size of available bilingual data and by the difficulty of "
    "modeling long-range dependencies. The advent of neural machine translation, built initially on recurrent "
    "encoder-decoder architectures and later on attention-based Transformer models, substantially advanced "
    "translation quality by learning continuous representations of source and target sequences directly from "
    "data. A more detailed treatment of this progression, together with supporting citations, is provided in "
    "Section II."
))

add(para('<b><i>C. Problem Statement</i></b>', "h2"))
add(para(
    "Despite these advances, deploying Indic-language translation in practice surfaces problems that are not "
    "fully addressed by the translation model alone. First, Indic scripts exhibit considerable orthographic and "
    "morphological diversity, and correct handling of tokenization, transliteration, and script-specific "
    "postprocessing is essential to producing usable output. Second, real-world information is rarely confined "
    "to typed text: users may need to translate spoken utterances, photographs of signage or printed material, or "
    "structured documents such as PDF and DOCX files, each of which demands a distinct extraction step before "
    "translation can occur. Third, when a translation model or an auxiliary library is embedded inside a "
    "long-running service, transient or rare internal failures can, if not explicitly contained, degrade the "
    "availability of the entire system over time rather than affecting only the individual request that triggered "
    "them. Finally, translation capabilities intended for Indian languages are frequently distributed across "
    "disconnected tools, one for text, another for speech, another for document conversion, which fragments the "
    "user experience and complicates integration into a single application."
))

add(para('<b><i>D. Research Motivation</i></b>', "h2"))
add(para(
    "These observations motivate the development of a unified framework in which a single, well-tested "
    "translation core is reused consistently across every input modality, rather than re-implemented or "
    "substituted per modality. Consolidating text, speech, image, and document translation behind one service "
    "also creates a natural point at which cross-cutting concerns, including language detection, caching, "
    "analytics, and failure handling, can be engineered once and inherited by every workflow, instead of being "
    "duplicated inconsistently across separate tools."
))

add(para('<b><i>E. Research Objectives</i></b>', "h2"))
add(para(
    "The research and engineering objectives pursued in this work are as follows: (1) integrate the pretrained "
    "IndicTrans2 model family for multilingual translation among English and ten Indian languages, without "
    "retraining or fine-tuning the underlying weights; (2) support multiple input modalities, namely text, "
    "speech, document, and image, through a shared translation core; (3) provide automatic source-language "
    "detection to reduce the burden of manual language selection on the end user; (4) support direct Indic-to-"
    "Indic translation using a dedicated model direction, rather than pivoting every regional-language pair "
    "through English; (5) design a modular, layered service architecture that separates presentation, API "
    "orchestration, translation inference, and infrastructure concerns; (6) analyze the runtime performance "
    "characteristics of the translation pipeline, including latency and caching behavior, through an integrated "
    "benchmarking module; and (7) improve the operational reliability of translation inference by identifying "
    "and addressing failure modes that arise from long-running, concurrently accessed inference processes."
))

add(para('<b><i>F. Main Contributions</i></b>', "h2"))
add(para(
    "It is important to state precisely what this work contributes, and what it does not. IndicBridge does not "
    "propose a new Transformer variant, does not train or fine-tune IndicTrans2, and does not introduce a new "
    "parallel corpus. The contributions of this work are engineering and systems-oriented, situated in the "
    "integration and operationalization of an existing pretrained model family, and are summarized as follows: "
    "a unified multimodal translation architecture in which text, speech, document, and image translation "
    "workflows converge on a single shared inference core, rather than maintaining separate, duplicated "
    "translation logic per modality; an end-to-end pipeline integration connecting automatic speech recognition "
    "(Whisper), neural machine translation (IndicTrans2), and neural text-to-speech synthesis (Meta MMS-TTS) into "
    "a single speech-translation workflow, and connecting optical character recognition (EasyOCR) with the same "
    "translation core for image-based translation; a model-direction routing mechanism that selects among "
    "English-to-Indic, Indic-to-English, and Indic-to-Indic pretrained models based on the requested language "
    "pair, avoiding unnecessary pivot translations for direct regional-language pairs; a reliability architecture "
    "for the inference pipeline, including process-based isolation of an identified unsafe third-party "
    "postprocessing operation, pipeline-level locking to prevent concurrent corruption of shared processor state, "
    "and bounded-timeout recovery with guaranteed cleanup of failed workers; an operational evaluation of this "
    "reliability architecture under sustained, real-inference load, including a controlled stress test and "
    "concurrent-request testing, reporting measured thread counts, process counts, and success rates rather than "
    "assumed behavior; and a modular service architecture, comprising independently addressable translation, "
    "speech, vision, document, analytics, and benchmarking services behind a common API layer, intended to be "
    "extensible to further modalities or languages without restructuring the core translation logic."
))

add(para(
    "The remainder of this paper is organized as follows. Section II reviews related work in rule-based, "
    "statistical, and neural machine translation, with particular attention to Transformer architectures, "
    "multilingual translation, and prior research targeting Indian languages, and situates IndicBridge relative "
    "to this body of work. Section III formalizes the multilingual translation problem addressed by the system "
    "and specifies its functional and non-functional requirements, together with the supported language scope. "
    "Section IV presents the proposed IndicBridge framework, including its layered architecture, "
    "translation-direction routing mechanism, and functional modules. Section V details the methodology, "
    "including the reliability architecture of the inference pipeline and the speech, OCR, and document "
    "workflows. Section VI formalizes the mathematical basis of the translation pipeline, Section VII presents "
    "algorithmic descriptions of the core workflows, Sections VIII and IX describe the experimental setup and "
    "report results, Section X provides a functional comparison against related systems, Sections XI through XIII "
    "discuss applications, limitations, and future work, and Section XIV concludes the paper."
))

# =====================================================================
# II. RELATED WORK AND LITERATURE REVIEW
# =====================================================================

add(heading("II. RELATED WORK AND LITERATURE REVIEW"))

add(para('<b><i>A. Rule-Based Machine Translation</i></b>', "h2"))
add(para(
    "The earliest machine translation systems relied on manually engineered transfer rules, bilingual "
    "dictionaries, and morphological analyzers to convert source-language structures into target-language "
    "structures. These rule-based systems could achieve reasonable accuracy within narrowly scoped domains but "
    "required substantial linguistic engineering effort for each new language pair and generalized poorly to "
    "constructions not anticipated by their rule sets, a limitation that proved especially acute for "
    "morphologically rich Indian languages."
))

add(para('<b><i>B. Statistical Machine Translation</i></b>', "h2"))
add(para(
    "Statistical machine translation reframed translation as a probabilistic estimation problem, learning "
    "alignment and phrase-translation probabilities from parallel corpora rather than encoding linguistic rules "
    "by hand. Brown et al. introduced the foundational statistical models of translation that underpinned this "
    "era [1]. While statistical approaches reduced the manual engineering burden relative to rule-based systems, "
    "their reliance on phrase-level statistics limited their ability to model long-range syntactic dependencies, "
    "and their translation quality remained closely tied to the volume of parallel data available, a persistent "
    "constraint for Indian language pairs."
))

add(para('<b><i>C. Neural Machine Translation</i></b>', "h2"))
add(para(
    "Neural machine translation replaced discrete phrase tables with continuous vector representations learned "
    "end-to-end by neural networks. Sutskever et al. demonstrated that sequence-to-sequence learning with "
    "recurrent neural networks could map a variable-length source sequence to a variable-length target sequence "
    "using an encoder-decoder architecture [2]. Gehring et al. subsequently showed that convolutional "
    "sequence-to-sequence architectures could achieve competitive translation quality with greater "
    "parallelizability than recurrent models [23]. This formulation allowed networks to learn translation "
    "directly from parallel data without hand-specified alignment rules, and it established the encoder-decoder "
    "pattern that subsequent neural architectures, including Transformer-based models, continue to follow."
))

add(para('<b><i>D. Attention Mechanisms</i></b>', "h2"))
add(para(
    "Early encoder-decoder models compressed an entire source sentence into a single fixed-length vector, which "
    "constrained performance on longer sequences. Bahdanau et al. addressed this limitation by introducing an "
    "attention mechanism that allows the decoder to selectively attend to different positions of the source "
    "sequence at each decoding step, jointly learning to align and translate rather than relying on a single "
    "bottleneck representation [3]. Attention substantially improved translation quality on longer sentences and "
    "became a foundational component of subsequent architectures."
))

add(para('<b><i>E. Transformer Architecture</i></b>', "h2"))
add(para(
    "Vaswani et al. introduced the Transformer architecture, which dispenses with recurrence entirely and "
    "relies solely on self-attention and feed-forward layers to model dependencies between input and output "
    "tokens [4]. By enabling substantially greater parallelization during training and improving the modeling of "
    "long-range dependencies, the Transformer became the dominant architecture for neural machine translation "
    "and forms the architectural basis of the IndicTrans2 models integrated in this work. Subword tokenization "
    "schemes, including byte-pair encoding [9] and SentencePiece [10], are commonly used to prepare text for "
    "such models, and pretraining paradigms building on the Transformer encoder, such as BERT [11], further "
    "demonstrated the architecture's versatility beyond translation."
))

add(para('<b><i>F. Multilingual Neural Machine Translation</i></b>', "h2"))
add(para(
    "Subsequent research extended neural machine translation from bilingual models to multilingual models "
    "capable of translating among many languages within a single network. Johnson et al. demonstrated that a "
    "single sequence-to-sequence model, conditioned on a target-language token, could perform translation across "
    "multiple language pairs, including limited zero-shot translation between pairs not explicitly observed "
    "during training [5]. Artetxe and Schwenk further explored massively multilingual sentence representations "
    "for cross-lingual transfer [26], and later efforts such as M2M-100 [25] and No Language Left Behind (NLLB) "
    "[12] scaled multilingual translation to over one hundred and two hundred languages respectively within a "
    "single model. This line of work established that shared multilingual representations could improve "
    "translation quality for lower-resource languages by allowing them to benefit from data available for "
    "related or higher-resource languages, a principle directly relevant to Indian language translation, where "
    "individual regional languages often have comparatively little parallel data on their own."
))

add(para('<b><i>G. Indian Language Translation Research</i></b>', "h2"))
add(para(
    "AI4Bharat has produced a sustained body of work targeting machine translation for Indian languages "
    "specifically. Ramesh et al. introduced Samanantar, described as the largest publicly available parallel "
    "corpus for Indic languages at the time of its release, addressing the parallel-data scarcity that "
    "constrains statistical and neural approaches alike for these languages [6]. Building on this data effort, "
    "AI4Bharat subsequently released the IndicTrans2 model family, a set of Transformer-based translation models "
    "covering English and twenty-two scheduled Indian languages, including dedicated English-to-Indic, "
    "Indic-to-English, and Indic-to-Indic model directions, along with an accompanying toolkit, IndicTransToolkit, "
    "for script-aware preprocessing and postprocessing of Indic text, itself relying in part on the IndicNLP "
    "library [27] and the Moses tokenizer [28] [7]. IndicBridge integrates these pretrained IndicTrans2 models "
    "directly, rather than training new translation models, and adopts the same three-direction routing "
    "structure exposed by the model release."
))

add(para('<b><i>H. Speech Translation</i></b>', "h2"))
add(para(
    "Speech translation systems combine automatic speech recognition with machine translation, either as a "
    "cascaded pipeline or as an end-to-end model. Radford et al. introduced Whisper, a Transformer-based "
    "automatic speech recognition model trained on a large and diverse corpus of multilingual and multitask "
    "supervised audio data, demonstrating robust transcription performance across many languages without "
    "requiring dataset-specific fine-tuning [8]. Meta's Massively Multilingual Speech project similarly extended "
    "speech technology, including text-to-speech synthesis, to over one thousand languages [21]. IndicBridge "
    "adopts a cascaded architecture in which Whisper performs transcription, IndicTrans2 performs translation of "
    "the transcribed text, and a Massively Multilingual Speech text-to-speech model synthesizes the translated "
    "audio, rather than training a joint speech-translation model."
))

add(para('<b><i>I. OCR-Assisted Translation</i></b>', "h2"))
add(para(
    "Optical character recognition provides a mechanism for extracting textual content from images, enabling "
    "translation of information that exists only as printed or handwritten text within a photograph or scanned "
    "document, rather than as machine-readable text. Baek et al. introduced the Character Region Awareness for "
    "Text Detection (CRAFT) method, which localizes individual text regions within an image and underlies the "
    "text-detection stage of several open-source OCR toolkits [20]. Systems that combine OCR with machine "
    "translation typically treat OCR as an independent preprocessing stage that produces a text sequence "
    "subsequently passed, unmodified, to the translation model, an architecture that IndicBridge follows using "
    "the EasyOCR engine, while explicitly reporting the OCR engine's own confidence score alongside the "
    "translated output so that recognition uncertainty remains visible to the end user rather than being "
    "silently absorbed into the translation step."
))

add(para('<b><i>J. Existing Translation Platforms and Frameworks</i></b>', "h2"))
add(para(
    "A number of translation platforms, both commercial and open-source, provide multilingual translation "
    "through web or API interfaces, and some Indian-language-focused efforts additionally expose speech or "
    "document translation capabilities. Open-source neural machine translation toolkits such as OpenNMT [24] and "
    "Marian [13] provide reusable training and inference infrastructure for translation models generally, "
    "including models trained on Indian language pairs, but do not themselves prescribe a multimodal service "
    "architecture. Publicly documented performance figures for commercial translation platforms are generally "
    "reported by their respective providers under evaluation conditions that are not directly reproducible or "
    "comparable across systems, and this paper accordingly does not restate or compare against specific "
    "proprietary benchmark figures; where a live comparison against an external translation API is relevant, it "
    "is discussed in this work strictly as a benchmarking capability of the framework rather than as a claimed "
    "quality result. What is more consistently observable in publicly documented systems is architectural: "
    "translation, speech, and document conversion capabilities are frequently offered as separate products or "
    "separate API surfaces rather than as a single integrated pipeline sharing one translation core."
))

add(para('<b><i>K. Research Gap</i></b>', "h2"))
add(para(
    "The literature reviewed above establishes two relatively distinct concerns. One body of work, exemplified "
    "by IndicTrans2 and Samanantar, focuses on the translation model and its training data, addressing the "
    "modeling and data-scarcity challenges intrinsic to Indian languages. A separate, comparatively sparse body "
    "of practice concerns how such a model is operated as a dependable, multimodal service once training is "
    "complete, an engineering question that receives markedly less attention in the research literature than "
    "model architecture or training data curation. Existing systems, whether research prototypes or deployed "
    "products, tend to address a single modality at a time, typically text, and rarely document the operational "
    "reliability of the inference pipeline under sustained or concurrent load, particularly when that pipeline "
    "depends on third-party libraries whose internal failure modes are not otherwise characterized. IndicBridge "
    "addresses this gap by investigating the integration and operational engineering required to expose a single "
    "pretrained multilingual translation core through text, speech, image, and document interfaces within one "
    "framework, and by explicitly characterizing and addressing a reliability defect discovered in the inference "
    "pipeline's handling of a third-party postprocessing dependency, validating the resulting design through "
    "controlled stress and concurrency testing rather than through translation-quality metrics alone."
))

_t1_header = ["Approach / System", "Paradigm", "Indic Focus", "Text", "Speech", "OCR", "Docs", "Analytics"]
_t1_rows = [
    ["Rule-Based MT (pre-statistical era)", "Rule-based transfer", "Limited", "Yes", "No", "No", "No", "No"],
    ["Statistical MT [1]", "Phrase/word alignment", "General", "Yes", "No", "No", "No", "No"],
    ["Seq2Seq NMT [2]", "Recurrent enc-dec", "General", "Yes", "No", "No", "No", "No"],
    ["Attention NMT [3]", "Attention enc-dec", "General", "Yes", "No", "No", "No", "No"],
    ["Transformer NMT [4]", "Self-attention enc-dec", "General", "Yes", "No", "No", "No", "No"],
    ["Multilingual NMT [5]", "Shared multilingual enc-dec", "Multilingual", "Yes", "No", "No", "No", "No"],
    ["IndicTrans2 / AI4Bharat [7]", "Transformer NMT, Indic", "Indian (22)", "Yes", "No", "No", "No", "No"],
    ["Whisper [8] (ASR only)", "Transformer speech-to-text", "Multilingual", "N/A", "Transcribe only", "No", "No", "No"],
    ["IndicBridge (this work)", "Transformer NMT, integrated", "Indian (10)+En", "Yes", "Yes", "Yes", "Yes", "Yes"],
]
add(NextPageTemplate("FullWidth"))
add(PageBreak())
add(ieee_table(
    "COMPARATIVE ANALYSIS OF RELATED TRANSLATION APPROACHES",
    _t1_header, _t1_rows, [3.0, 2.0, 1.6, 0.8, 1.1, 0.8, 0.9, 1.1], "I", full_width=True,
))
add(para(
    "The comparison in Table I is organized along architectural and functional-coverage dimensions rather than "
    "translation-quality metrics, since the cited works report quality under differing datasets and evaluation "
    "protocols that are not directly commensurable. The table illustrates that the models and architectures "
    "reviewed in Sections II-B through II-G are predominantly evaluated and deployed as single-modality, "
    "text-based translation components. IndicTrans2 itself, which forms the translation core of IndicBridge, is "
    "similarly a text-to-text model without native speech, OCR, or document interfaces. Whisper, positioned "
    "separately in the table, contributes automatic speech recognition rather than translation. IndicBridge does "
    "not compete with these works at the level of the translation model; rather, it occupies the row that the "
    "reviewed literature leaves largely unaddressed, namely the integration of an existing multilingual NMT model "
    "into a single framework spanning text, speech, image, and document modalities, combined with runtime "
    "analytics and benchmarking of the resulting pipeline.", "body_noindent",
))
add(NextPageTemplate("TwoCol"))
add(PageBreak())

# =====================================================================
# III. SYSTEM REQUIREMENTS AND PROBLEM FORMULATION
# =====================================================================

add(heading("III. SYSTEM REQUIREMENTS AND PROBLEM FORMULATION"))

add(para('<b><i>A. Problem Definition</i></b>', "h2"))
add(para(
    "The core translation task addressed by IndicBridge is formalized as follows. Let <i>x</i> denote a "
    "source-language token sequence, let <i>L<sub>s</sub></i> denote the source language, and let "
    "<i>L<sub>t</sub></i> denote the target language. The objective of the translation model is to produce a "
    "target-language sequence <i>y</i> that maximizes the conditional probability of <i>y</i> given the source "
    "sequence and the specified source and target languages, as formalized in Equation (1) of Section VI-A. In "
    "IndicBridge, this conditional distribution is not learned anew; it is realized by one of three pretrained "
    "IndicTrans2 models, selected according to the (<i>L<sub>s</sub></i>, <i>L<sub>t</sub></i>) pair, as described "
    "in Section IV-C. When <i>L<sub>s</sub></i> is not supplied by the user, the system first estimates it via an "
    "automatic language-detection step, after which the same formulation applies using the detected language in "
    "place of a user-specified <i>L<sub>s</sub></i>. For non-textual modalities, <i>x</i> is not the raw input "
    "but a text sequence derived from it: for speech input, <i>x</i> is the transcription produced by an "
    "automatic speech recognition model; for image input, <i>x</i> is the text extracted by an optical character "
    "recognition engine; for document input, <i>x</i> is text extracted from the document's paragraph or page "
    "structure. In every case, the derived sequence <i>x</i> is subsequently translated using the same underlying "
    "formulation, so that the multimodal front end of the system converges on a single, shared text-translation "
    "objective."
))

add(para('<b><i>B. Functional Requirements</i></b>', "h2"))
add(para(
    "The functional requirements derived from this problem definition are as follows: the system shall accept "
    "plain-text input for direct translation; the system shall accept audio input and produce both a "
    "transcription and a translated, synthesized speech output; the system shall accept image input containing "
    "printed or rendered text and produce both the extracted text and its translation; the system shall accept "
    "document input in PDF, DOCX, or plain-text form and produce a translated document preserving paragraph "
    "structure; the system shall support automatic detection of the source language when the source language is "
    "not explicitly specified; the system shall report translation-related runtime metrics, including request "
    "counts, cache behavior, and per-direction usage, through an analytics interface; and the system shall "
    "provide a benchmarking interface capable of measuring inference latency across supported language pairs."
))

add(para('<b><i>C. Non-Functional Requirements</i></b>', "h2"))
add(para(
    "Beyond functional coverage, the system is required to satisfy several non-functional properties that "
    "determine its suitability for sustained operation. Reliability requires that a failure or unexpected delay "
    "within a single translation request, including failures originating in third-party inference libraries, "
    "must not degrade the availability of subsequent, unrelated requests. Modularity requires that each "
    "modality-specific capability, namely speech, OCR, and document translation, be implemented as an "
    "independently addressable service that depends on, but does not duplicate, the shared translation core. "
    "Bounded failure handling requires that every inference operation be subject to an explicit timeout and a "
    "defined recovery procedure, rather than being permitted to block indefinitely. Responsiveness requires that "
    "system health and status information remain available even while translation inference is in progress or "
    "recovering from a fault. Extensibility requires that additional languages or modalities be addable without "
    "restructuring the translation core or its routing logic. Correct Unicode and script handling is required "
    "throughout the pipeline, given the range of Brahmic and other scripts used by the supported languages. "
    "Finally, API interoperability requires that all functionality be exposed through a documented, versioned "
    "REST interface suitable for consumption by the bundled web client or by third-party integrations."
))

add(para('<b><i>D. Supported Language Scope</i></b>', "h2"))
add(para(
    "IndicBridge supports translation among English and ten Indian regional languages, drawn from the language "
    "registry defined in the system's domain layer. Each language is associated with both an ISO-style two-letter "
    "code used throughout the application and API, and a FLORES-200 script-tagged code used when interfacing "
    "with the IndicTrans2 tokenizer and model, as specified by the underlying model release. The complete "
    "supported language scope is listed in Table II."
))

_t2_rows = [
    ["English", "en", "eng_Latn", "Latin"],
    ["Hindi", "hi", "hin_Deva", "Devanagari"],
    ["Tamil", "ta", "tam_Taml", "Tamil"],
    ["Telugu", "te", "tel_Telu", "Telugu"],
    ["Kannada", "kn", "kan_Knda", "Kannada"],
    ["Malayalam", "ml", "mal_Mlym", "Malayalam"],
    ["Bengali", "bn", "ben_Beng", "Bengali"],
    ["Marathi", "mr", "mar_Deva", "Devanagari"],
    ["Gujarati", "gu", "guj_Gujr", "Gujarati"],
    ["Punjabi", "pa", "pan_Guru", "Gurmukhi"],
    ["Odia", "or", "ory_Orya", "Odia"],
]
add(ieee_table(
    "SUPPORTED LANGUAGES AND LANGUAGE CODES",
    ["Language", "App. Code", "FLORES-200 Code", "Script"], _t2_rows, [1.4, 1.0, 1.4, 1.2], "II",
))
add(para(
    "As Table II indicates, the supported languages span seven distinct Brahmic scripts in addition to the "
    "Latin script used for English, and two languages, Hindi and Marathi, share the Devanagari script while "
    "remaining linguistically distinct. This diversity directly motivates the script-aware preprocessing and "
    "postprocessing stage discussed in Section V, since correct tokenization, normalization, and detokenization "
    "cannot be handled by a single script-agnostic procedure.", "body_noindent",
))

# =====================================================================
# IV. PROPOSED INDICBRIDGE FRAMEWORK
# =====================================================================

add(heading("IV. PROPOSED INDICBRIDGE FRAMEWORK"))

add(para('<b><i>A. Framework Overview</i></b>', "h2"))
add(para(
    "IndicBridge is organized as a service-oriented application in which a single translation core is shared "
    "across every supported input modality. A user interacts with a React and TypeScript web client, which "
    "communicates with a FastAPI backend over a versioned REST API. The backend exposes independent route groups "
    "for text translation, speech translation, image translation, document translation, translation analytics, "
    "and performance benchmarking, all of which ultimately invoke the same translation service rather than "
    "maintaining separate translation logic per modality. This design reflects the framework's central premise, "
    "introduced in Section I, that the engineering value of the system lies in consistent reuse of one inference "
    "core across heterogeneous input types, rather than in the translation model itself."
))

add(para('<b><i>B. Layered Architecture</i></b>', "h2"))
add(para(
    "The backend is organized into distinct architectural layers. The presentation layer, implemented in React "
    "with TypeScript and Tailwind CSS, provides page-level workflows for translation, speech, OCR, documents, "
    "analytics, benchmarking, history, and settings, communicating with the backend exclusively through a typed "
    "service layer that maps API responses onto internal application types. The API layer, implemented with "
    "FastAPI, exposes versioned REST endpoints, applies rate limiting and structured request logging as "
    "cross-cutting middleware, and translates internal domain exceptions into appropriate HTTP responses. "
    "Beneath the API layer, an application and service orchestration layer coordinates the modality-specific "
    "workflows, for example sequencing transcription, translation, and speech synthesis for a single "
    "speech-translation request. The translation engine layer encapsulates the IndicTrans2 model loader, the "
    "language-detection component, the translation cache, and the inference pipeline described in Section V. "
    "Adjacent to the translation engine, dedicated multimodal service modules wrap Whisper for speech "
    "recognition, Meta MMS-TTS for speech synthesis, and EasyOCR for text extraction from images, each of which "
    "produces or consumes plain text so that all modalities converge on the same translation core. Finally, an "
    "infrastructure and persistence layer manages configuration, structured logging, a MongoDB-backed connection "
    "for system status reporting, and on-disk caching of downloaded model weights, keeping cross-cutting "
    "technical concerns out of the domain and translation logic."
))

add(para('<b><i>C. Translation Direction Routing</i></b>', "h2"))
add(para(
    "A central architectural decision in IndicBridge concerns how a requested (<i>L<sub>s</sub></i>, "
    "<i>L<sub>t</sub></i>) language pair is mapped onto one of the three pretrained IndicTrans2 model directions "
    "released by AI4Bharat: English-to-Indic, Indic-to-English, and Indic-to-Indic. Rather than pivoting every "
    "regional-language-to-regional-language request through English, which would compound translation error "
    "across two inference passes, IndicBridge routes a request directly to the Indic-to-Indic model whenever "
    "neither the source nor the target language is English, reserving the English-to-Indic and Indic-to-English "
    "models for requests in which English is, respectively, the source or the target language. This routing "
    "decision is made deterministically from the requested language pair prior to model invocation, and each of "
    "the three model directions is loaded lazily as a singleton on first use and subsequently reused across "
    "requests, avoiding repeated model loading while also avoiding the memory cost of loading all three "
    "directions before they are needed."
))

add(para('<b><i>D. Functional Modules</i></b>', "h2"))
add(para(
    "1) <i>Text Translation:</i> The text-translation module accepts a source string together with either an "
    "explicit source language or a request for automatic detection, applies script-aware preprocessing, invokes "
    "the appropriately routed IndicTrans2 model, and returns the translated text together with metadata "
    "including the resolved translation direction, cache status, and processing time.", "body_noindent",
))
add(para(
    "2) <i>Speech Translation:</i> The speech-translation module accepts an audio file, produces a transcription "
    "using Whisper, passes the transcribed text through the same text-translation pathway described above, and "
    "synthesizes the translated text into speech using Meta MMS-TTS, returning the transcription, the translated "
    "text, and the synthesized audio in a single response.", "body_noindent",
))
add(para(
    "3) <i>OCR Translation:</i> The OCR-translation module accepts an image file, extracts text using EasyOCR "
    "together with the engine's own confidence score, and passes the extracted text through the shared "
    "text-translation pathway, returning the extracted text, its OCR confidence, and its translation.",
    "body_noindent",
))
add(para(
    "4) <i>Document Translation:</i> The document-translation module accepts a PDF, DOCX, or plain-text file, "
    "extracts its textual content while preserving paragraph structure, translates each extracted segment "
    "through the shared translation pathway, and reconstructs a translated document in the original format.",
    "body_noindent",
))
add(para(
    "5) <i>Analytics:</i> The analytics module records translation events, including language pairs, "
    "cache-hit status, latency, and error occurrences, and exposes aggregate usage statistics through a "
    "dedicated endpoint consumed by the web client's analytics dashboard.", "body_noindent",
))
add(para(
    "6) <i>Benchmarking:</i> The benchmarking module measures inference latency across selected language pairs "
    "using the framework's own translation pathway, and additionally supports an optional, explicitly separate "
    "comparison invocation against an external translation API for reference purposes; this capability is "
    "presented here strictly as a measurement instrument that the framework provides, and any specific "
    "comparative figures obtained from it are reserved for the evaluation presented in Section IX.",
    "body_noindent",
))

add(figures.fig1())
add(para(
    "Figure 1 depicts the complete request path from the end user through the presentation and API layers to "
    "the shared translation core and back. The web client, positioned at the top of the diagram, issues "
    "requests to the FastAPI layer, which dispatches each request to the service corresponding to its modality: "
    "text, speech, OCR, document, analytics, or benchmarking. The speech, OCR, and document services each "
    "perform a modality-specific extraction step, Whisper transcription, EasyOCR recognition, or document text "
    "extraction respectively, before handing the resulting text to the translation core, illustrating the "
    "convergence of all modalities onto a single inference pathway described in Section IV-A. Within the "
    "translation core, language detection, preprocessing, direction-based model routing, and postprocessing are "
    "shown as sequential stages, with the router selecting among the three IndicTrans2 model directions "
    "introduced in Section IV-C. The translation cache and the on-disk model weight cache are shown as auxiliary "
    "components accessed by the core and the router respectively, while MongoDB is shown supporting analytics "
    "and system-status persistence rather than the translation path itself.", "body_noindent",
))

add(figures.fig2())
add(para(
    "Figure 2 details the internal control flow of a single text-translation request, which, as established in "
    "Section IV-A, is the pathway ultimately reached by every modality after its respective extraction step. "
    "Following input validation, the workflow determines the source language either through the automatic "
    "language-detection component or from an explicit user selection, after which the resolved text undergoes "
    "Unicode normalization and script-aware preprocessing appropriate to the languages involved. The "
    "translation-direction selection stage then determines which of the three IndicTrans2 model directions "
    "applies to the requested language pair, following the routing logic described in Section IV-C. Before "
    "invoking the model, the pipeline checks the translation cache for an existing entry matching the source "
    "text, source language, and target language; on a cache hit, the previously computed translation is "
    "returned directly, while on a cache miss, the model performs inference, after which the raw model output "
    "passes through a postprocessing stage before the resulting translation is written back into the cache and "
    "returned as the final output. This cache-hit/cache-miss distinction is significant to the reliability "
    "discussion in Section V-H, since only the cache-miss path invokes the model and its associated third-party "
    "postprocessing dependency, and it is specifically this path that is the subject of the process-isolation "
    "and pipeline-locking mechanisms introduced there.", "body_noindent",
))

# =====================================================================
# V. METHODOLOGY
# =====================================================================

add(heading("V. METHODOLOGY"))

add(para('<b><i>A. Translation Input Processing</i></b>', "h2"))
add(para(
    "Every translation request, irrespective of the modality through which it originates, is subjected to a "
    "common input-processing stage before reaching the model. Input validation first rejects empty or "
    "whitespace-only text, using an explicit non-empty check, and enforces a maximum input length of 5,000 "
    "characters, beyond which a request is rejected rather than silently truncated. Accepted text then passes "
    "through a whitespace and sentence-boundary cleaning step that collapses redundant whitespace while "
    "preserving sentence structure. Text exceeding a configured chunk threshold of 300 characters is split at "
    "sentence boundaries into smaller segments prior to inference, since the underlying model imposes a bounded "
    "maximum sequence length; the resulting segments are translated as a batch and their outputs are "
    "subsequently rejoined, allowing the system to translate paragraph-length input without truncation while "
    "keeping any single inference call within the model's effective context budget. Automatic language "
    "detection, described in Section V-B, is invoked at this stage whenever the caller specifies an "
    "automatic-detection source language rather than an explicit one."
))

add(para('<b><i>B. Language Identification</i></b>', "h2"))
add(para(
    "When the source language is not explicitly supplied, IndicBridge performs automatic language identification "
    "on the input text prior to translation. The detected language, together with its confidence score, is "
    "logged and returned to the caller alongside the translation result, distinguishing a user-specified source "
    "language from one obtained through automatic detection so that downstream consumers, including the web "
    "client's confidence display, can present this distinction transparently rather than presenting a guess as "
    "though it were user intent."
))

add(para('<b><i>C. IndicTrans2 Model Integration</i></b>', "h2"))
add(para(
    "The translation core of IndicBridge is built entirely on the pretrained IndicTrans2 model family released "
    "by AI4Bharat [7]; no model weights are trained, fine-tuned, or otherwise modified as part of this work. "
    "IndicTrans2 is distributed as three separate distilled Transformer models, each specialized for one "
    "translation direction: an English-to-Indic model, an Indic-to-English model, and an Indic-to-Indic model. "
    "IndicBridge integrates all three directly from their published Hugging Face model repositories using the "
    "Hugging Face Transformers library [19] for model loading, tokenization, and autoregressive generation, and "
    "the PyTorch runtime [18] as the underlying tensor-computation framework. Each model direction is loaded "
    "lazily: no model is loaded into memory until the first request requiring that direction is received, after "
    "which the loaded model, its tokenizer, and its resolved compute device are cached in a process-wide "
    "singleton and reused for every subsequent request in that direction. In parallel with lazy loading, "
    "downloaded model weights are cached to a dedicated local directory on disk, keyed by translation direction, "
    "so that only the first invocation of the application incurs a network download; every subsequent process "
    "start loads the corresponding model directly from local storage."
))

add(para('<b><i>D. Text Preprocessing</i></b>', "h2"))
add(para(
    "Prior to tokenization, source text is passed through IndicTransToolkit's <i>IndicProcessor</i>, the "
    "preprocessing and postprocessing companion library published alongside IndicTrans2. Preprocessing performs "
    "punctuation normalization, numeral normalization, and masking of entities such as URLs, email addresses, "
    "and numeric expressions behind placeholder tokens so that these entities pass through translation "
    "unmodified rather than being altered by the model. For Indic-script input, preprocessing additionally "
    "applies script-aware tokenization and, where required, transliteration into a canonical intermediate "
    "representation, using components from the IndicNLP library [27] and the Moses tokenizer [28] internally "
    "within IndicTransToolkit. For English input, tokenization instead follows the standard Moses tokenization "
    "convention. The output of this stage is a script- and direction-tagged token sequence suitable for the "
    "IndicTrans2 tokenizer."
))

add(para('<b><i>E. Transformer-Based Translation</i></b>', "h2"))
add(para(
    "IndicTrans2, in common with the broader family of models descending from the original Transformer proposal "
    "[4], is an encoder-decoder network in which self-attention layers allow every position in a sequence to "
    "attend to every other position, rather than processing the sequence strictly left to right as earlier "
    "recurrent architectures did. The encoder consumes the preprocessed, tokenized source sequence and produces "
    "a contextual representation for each source token, informed by the entire sequence through stacked "
    "self-attention and feed-forward layers. The decoder then generates the target sequence autoregressively, "
    "producing one token at a time, at each step attending both to the previously generated target tokens and to "
    "the encoder's source representation through cross-attention, following the architecture established for "
    "encoder-decoder attention models [3], [4]. Because the underlying model in this work is used exclusively "
    "for inference, IndicBridge does not alter this architecture; it configures autoregressive decoding using "
    "beam search with five beams, as specified in Section VIII-C, rather than greedy decoding, so that the "
    "decoder retains and compares multiple candidate continuations at each step and outputs the highest-scoring "
    "complete sequence at the end of decoding."
))

add(para('<b><i>F. Postprocessing and Context Reconstruction</i></b>', "h2"))
add(para(
    "The token sequence produced by the decoder is first detokenized by the Hugging Face tokenizer associated "
    "with the active model direction. The resulting text then passes through IndicTransToolkit's postprocessing "
    "stage, which reverses the transformations applied during preprocessing: masked entities are restored from "
    "their placeholder tokens to their original surface form, script-specific normalization is reapplied where "
    "necessary, for example correcting known Perso-Arabic script artifacts, and, for Indic-script targets, the "
    "intermediate representation is transliterated back into the target language's native script before a final "
    "detokenization step reconstructs natural word and sentence spacing. When a long input was split into "
    "multiple chunks prior to inference, the corresponding translated chunks are rejoined in their original "
    "order once each has been individually postprocessed, reconstructing a single translated output whose "
    "paragraph structure mirrors that of the source input. The final text is Unicode-normalized before being "
    "returned to the caller, ensuring consistent rendering of the target language's script across client "
    "platforms."
))

add(para('<b><i>G. Translation Cache</i></b>', "h2"))
add(para(
    "Repeated requests for an identical (source text, source language, target language) tuple are served from "
    "an in-memory translation cache rather than re-invoking the model. The cache is implemented as a bounded "
    "least-recently-used structure with a configured capacity of 512 entries; when the cache reaches capacity, "
    "the least recently accessed entry is evicted to accommodate a new one. A cache hit bypasses model inference "
    "entirely, returning the previously computed translation with a reported processing time of zero and an "
    "explicit cache-hit indicator in the response, as illustrated in the cache-hit branch of Fig. 2. This "
    "mechanism is particularly effective for the batch and demonstration workloads exercised during evaluation, "
    "in which identical language pairs and phrases recur, and it also serves the practical purpose of isolating "
    "genuine inference latency from cache-serving latency when interpreting the timing results reported in "
    "Section IX."
))

add(para('<b><i>H. Reliability and Concurrency Handling</i></b>', "h2"))
add(para(
    "Operating IndicTrans2 inference as a long-running, concurrently accessed service exposed a reliability "
    "defect that is not evident from single-request testing and is treated in this work as a primary engineering "
    "contribution rather than as an implementation detail. IndicTransToolkit's <i>IndicProcessor</i> communicates "
    "masking information between its preprocessing and postprocessing calls through an internal, unbounded "
    "queue: each preprocessing call enqueues one entry per input sentence, and each postprocessing call dequeues "
    "one entry per sentence it is asked to restore, with the dequeue operation blocking indefinitely if no entry "
    "is available. Investigation of the inference pipeline established that an auxiliary code path generating "
    "alternative translation candidates for the confidence-and-alternatives feature invoked postprocessing once "
    "per candidate beam width while invoking preprocessing only once for the same request, producing an "
    "imbalance between the number of enqueue and dequeue operations. Whenever this imbalance occurred, the "
    "corresponding postprocessing call blocked permanently, and because the pipeline's original timeout "
    "mechanism bounded this call using a thread pool, the calling thread could be released from waiting on the "
    "timeout, but the underlying worker thread itself could not be terminated, since a running thread cannot be "
    "forcibly stopped by another thread in the CPython runtime. Each such occurrence therefore leaked one "
    "permanently blocked thread. Empirical investigation of a running instance of the system, conducted after "
    "repeated exercising of this code path, found sixty-nine live threads within a single backend worker "
    "process, a level of accumulation sufficient to exhaust available CPU scheduling capacity and cause "
    "unrelated, otherwise well-formed translation requests to exceed their own timeout budgets, manifesting "
    "externally as sporadic translation failures with no apparent relationship to input content."
))
add(para(
    "The reliability architecture adopted to address this defect combines two complementary measures. First, "
    "the auxiliary alternative-candidate code path was restructured so that every postprocessing invocation is "
    "paired with its own preceding preprocessing invocation for the same request, restoring a strict one-to-one "
    "correspondence between enqueue and dequeue operations and eliminating the specific imbalance identified "
    "above. Second, and more generally, the preprocessing and postprocessing calls into the shared "
    "<i>IndicProcessor</i> instance were moved out of the request-handling thread and into a dedicated, "
    "persistent worker process, isolated from the main application process using Python's <i>multiprocessing</i> "
    "module configured with the <i>spawn</i> start method for cross-platform compatibility, including Windows, "
    "where the alternative <i>fork</i> start method is unavailable. Every call into this worker process is "
    "bounded by an explicit timeout; should a call fail to return within its allotted time, for any reason, the "
    "worker process is terminated outright and, if still alive following termination, forcibly killed, after "
    "which the process pool is discarded and transparently recreated for the next request. Because process "
    "termination, unlike thread termination, is enforced by the operating system rather than requested "
    "cooperatively, this mechanism can reclaim a hung worker regardless of what it is doing internally, closing "
    "the specific failure mode by which the original thread-based design accumulated unrecoverable state. A "
    "dedicated lock further serializes the full sequence of preprocessing, model inference, and postprocessing "
    "for a single logical translation request, preventing two concurrent requests from interleaving their use of "
    "the shared processor state in a way that could misattribute one request's masked-entity data to another. "
    "The IndicTrans2 model weights themselves remain resident in the main application process throughout, since "
    "only the lightweight, model-free text-processing step is isolated into the worker process; this preserves "
    "the lazy-singleton loading and reuse behavior described in Section V-C and avoids duplicating "
    "multi-gigabyte model memory across processes. Reliability engineering principles for bounding and isolating "
    "failure within a running service, including timeout-bounded calls and forced cleanup of failed workers, "
    "follow established production-reliability practice [22]. Section IX reports the outcome of stress and "
    "concurrency testing conducted against this architecture.", "body_noindent",
))

add(figures.fig3())
add(para(
    "Figure 3 depicts the reliability architecture described in Section V-H as it applies to a single "
    "translation request. Following lock acquisition, which serializes access to the shared <i>IndicProcessor</i> "
    "state across concurrent requests, the pipeline invokes preprocessing and postprocessing in the isolated "
    "worker process, while model inference itself is executed in the main process, where the IndicTrans2 weights "
    "are resident, consistent with the lazy-singleton loading strategy of Section V-C. The diagram's branching "
    "point represents the two possible outcomes of a call into the isolated worker: on success, the translated "
    "output proceeds directly to the caller; on timeout or failure, the worker process is terminated, its "
    "termination is confirmed through a join operation, the worker pool is discarded and will be transparently "
    "recreated on the next request, and a controlled, sanitized translation error is returned to the caller "
    "rather than propagating an internal exception or allowing the request to hang. In both outcomes, the "
    "pipeline lock is released once the sequence completes, permitting the next queued request to proceed.",
    "body_noindent",
))

add(para('<b><i>I. Speech Translation Pipeline</i></b>', "h2"))
add(para(
    "The speech-translation workflow accepts an uploaded audio file and produces a transcription, a translation, "
    "and a synthesized target-language audio response within a single request. Transcription is performed by "
    "Whisper [8], a Transformer-based automatic speech recognition model trained for robust multilingual and "
    "multitask transcription; IndicBridge loads a Whisper model of the \"base\" size, configured lazily in the "
    "same manner as the translation models, and additionally performs a duration check against the decoded audio "
    "prior to transcription to reject audio exceeding a configured maximum length with a clear error rather than "
    "incurring unbounded transcription time. The resulting transcription, together with Whisper's own detected "
    "source language when automatic detection is requested, is passed directly into the same text-translation "
    "pathway described in Sections V-A through V-H, so that speech translation reuses the identical "
    "preprocessing, model-routing, and postprocessing logic as direct text translation rather than maintaining a "
    "separate translation implementation. The translated text is then synthesized into speech using Meta's "
    "Massively Multilingual Speech text-to-speech models (MMS-TTS) [21], loaded per target language as a lazy "
    "singleton in the same pattern as the translation and transcription models; the resulting waveform is "
    "encoded as a WAV file and returned to the caller as base64-encoded audio alongside the transcription and "
    "translation text. During development of this pipeline, script-mismatched input, for example requesting "
    "synthesis of English-only text in a target language whose tokenizer recognizes none of the input "
    "characters, was found to produce a degenerate, empty tokenized input that caused the underlying synthesis "
    "model to fail with an unhandled internal error; this condition is now detected explicitly prior to invoking "
    "the synthesis model, and a controlled, descriptive error is raised in its place."
))

add(figures.fig4())
add(para(
    "Figure 4 traces the speech-translation workflow from audio ingestion to response assembly. Uploaded audio "
    "is first validated for duration before being passed to Whisper for transcription; the resulting text then "
    "enters the same translation pathway detailed in Fig. 2, rather than a modality-specific translation "
    "routine, before the translated text is synthesized into audio by MMS-TTS and encoded into a WAV response. "
    "All three transcription, translation, and synthesis stages are backed by independently loaded, lazily "
    "initialized models, and a failure in any single stage, for example the script-mismatch condition described "
    "above, is surfaced as a distinct, descriptive error rather than an opaque failure of the entire request.",
    "body_noindent",
))

add(para('<b><i>J. OCR-Based Image Translation</i></b>', "h2"))
add(para(
    "The OCR-translation workflow accepts an uploaded image and applies EasyOCR, an open-source text-detection "
    "and recognition toolkit whose text-detection stage is based on the Character Region Awareness for Text "
    "Detection (CRAFT) method [20], to extract text regions from the image. EasyOCR is configured with a "
    "restricted language subset in IndicBridge, covering English, Hindi, Tamil, Telugu, Kannada, Bengali, and "
    "Marathi; this subset is narrower than the eleven languages supported by the translation core itself, since "
    "it reflects the set of Indic scripts for which the underlying OCR engine provides trained recognition "
    "models, and the discrepancy is surfaced explicitly to the user through a dedicated OCR-supported-languages "
    "endpoint rather than being silently assumed. Extracted text regions are returned by EasyOCR together with a "
    "per-region confidence score; IndicBridge aggregates these regions into a single text block in reading order "
    "and reports an overall OCR confidence value alongside the extracted text, computed as in Equation (9) of "
    "Section VI-I, so that recognition uncertainty remains visible to the caller rather than being absorbed "
    "silently into the subsequent translation step. The aggregated extracted text is then passed to the shared "
    "text-translation pathway in the same manner as transcribed speech, again reusing the identical "
    "preprocessing, routing, and postprocessing logic described in Sections V-A through V-H."
))

add(figures.fig5())
add(para(
    "Figure 5 illustrates the OCR-translation workflow. An uploaded image is processed by EasyOCR's detection "
    "and recognition components, yielding text regions and associated confidence scores that are aggregated in "
    "reading order into a single extracted text block; an overall confidence figure derived from this "
    "aggregation is retained alongside the text rather than discarded. The aggregated text is submitted to the "
    "shared translation pathway of Fig. 2, and the response returned to the caller combines the extracted text, "
    "its confidence, and its translation, allowing the client to present both the recognition and translation "
    "stages of the workflow rather than only the final translated output.", "body_noindent",
))

add(para('<b><i>K. Document Translation</i></b>', "h2"))
add(para(
    "The document-translation workflow accepts files in plain-text (TXT), Microsoft Word (DOCX), and Portable "
    "Document Format (PDF) form. For each format, a format-specific extraction step recovers the document's "
    "textual content while preserving its paragraph structure: plain-text files are read directly, DOCX files "
    "are parsed for their paragraph sequence, and PDF files have their text extracted page by page. Extracted "
    "paragraphs exceeding the chunking threshold described in Section V-A are split at sentence boundaries prior "
    "to translation in the same manner as any other long input, and each resulting segment is translated through "
    "the shared translation pathway before the translated segments are reassembled in their original paragraph "
    "order, so that the output document mirrors the structural layout of the source. For output formats "
    "requiring Indic-script rendering, the reconstruction step selects a Unicode font capable of rendering the "
    "target script, falling back to a default font with an explicit logged warning when no suitable Indic font "
    "is available in the deployment environment, rather than silently producing a document with unrenderable "
    "glyphs. The reconstructed, translated document is returned to the caller in the same file format as the "
    "input."
))

add(figures.fig6())
add(para(
    "Figure 6 depicts the document-translation pipeline. Following format-specific extraction and preservation "
    "of paragraph boundaries, paragraphs exceeding the chunking threshold are split prior to translation, each "
    "segment is translated through the pathway of Fig. 2, and translated segments are reassembled in original "
    "order. Document reconstruction additionally performs Unicode font selection appropriate to the target "
    "script before producing the final translated document, addressing a rendering concern that does not arise "
    "in plain-text or speech output but is necessary for correctly displaying Indic scripts within a "
    "reconstructed document file.", "body_noindent",
))

# =====================================================================
# VI. MATHEMATICAL FORMULATION
# =====================================================================

add(heading("VI. MATHEMATICAL FORMULATION"))

add(para('<b><i>A. Multilingual Translation Objective</i></b>', "h2"))
add(para(
    "As introduced in Section III-A, the translation task realized by IndicBridge is formalized as the "
    "selection of a target sequence <i>y</i> that maximizes the conditional probability of <i>y</i> given a "
    "source sequence <i>x</i>, a source language <i>L<sub>s</sub></i>, and a target language <i>L<sub>t</sub></i>:"
))
add(equation_row("y* = argmax<sub>y</sub>&nbsp; P(y | x, L<sub>s</sub>, L<sub>t</sub>)", 1))
add(para(
    "This conditional distribution is realized by one of the three pretrained IndicTrans2 model directions "
    "selected according to the routing rule of Section IV-C, and Equation (1) is not learned or re-estimated at "
    "any point within IndicBridge; it is inherited from the pretrained model's own training.", "body_noindent",
))

add(para('<b><i>B. Scaled Dot-Product Attention</i></b>', "h2"))
add(para(
    "The self-attention mechanism underlying the Transformer architecture, and by inheritance IndicTrans2, "
    "computes attention weights over a set of key vectors for each query vector, and applies these weights to a "
    "corresponding set of value vectors:"
))
add(equation_row("Attention(Q, K, V) = softmax(QK<super>T</super> / &radic;d<sub>k</sub>) V", 2))
add(para(
    "Here, <i>Q</i>, <i>K</i>, and <i>V</i> denote the query, key, and value matrices respectively, each derived "
    "from the input representation through a learned linear projection, and <i>d<sub>k</sub></i> denotes the "
    "dimensionality of the key vectors. The scaling factor 1/&radic;<i>d<sub>k</sub></i> counteracts the "
    "tendency of the dot product <i>QK<super>T</super></i> to grow large in magnitude as <i>d<sub>k</sub></i> "
    "increases, which would otherwise push the softmax function into regions of extremely small gradient [4].",
    "body_noindent",
))

add(para('<b><i>C. Multi-Head Attention</i></b>', "h2"))
add(para(
    "Rather than computing a single attention function, the Transformer computes attention in parallel across "
    "multiple learned projection subspaces, referred to as heads, and concatenates the result:"
))
add(equation_row("MultiHead(Q, K, V) = Concat(head<sub>1</sub>, &#8230;, head<sub>h</sub>) W<super>O</super>", 3))
add(equation_row("head<sub>i</sub> = Attention(QW<sub>i</sub><super>Q</super>, KW<sub>i</sub><super>K</super>, VW<sub>i</sub><super>V</super>)", 4))
add(para(
    "where <i>W<sub>i</sub><super>Q</super></i>, <i>W<sub>i</sub><super>K</super></i>, and "
    "<i>W<sub>i</sub><super>V</super></i> are per-head learned projection matrices and <i>W<super>O</super></i> "
    "is a learned output projection applied to the concatenated head outputs. This formulation allows the model "
    "to attend jointly to information from different representation subspaces at different sequence positions, "
    "a property Vaswani et al. identify as beneficial relative to a single attention head of equivalent total "
    "dimensionality [4].", "body_noindent",
))

add(para('<b><i>D. Autoregressive Translation Probability</i></b>', "h2"))
add(para(
    "The decoder factorizes the probability of the full target sequence <i>y</i> = (<i>y</i><sub>1</sub>, "
    "&#8230;, <i>y<sub>T</sub></i>) as a product of per-token conditional probabilities, each conditioned on all "
    "previously generated tokens and the source sequence:"
))
add(equation_row("P(y | x) = &prod;<sub>t=1</sub><super>T</super> P(y<sub>t</sub> | y<sub>&lt;t</sub>, x)", 5))
add(para(
    "This factorization is the basis of autoregressive decoding as executed by IndicTrans2's decoder at "
    "inference time in IndicBridge, and, as discussed in Section VI-F, the search over candidate sequences under "
    "this factorization is carried out using beam search rather than exhaustive enumeration.", "body_noindent",
))

add(para('<b><i>E. Cross-Entropy Training Objective</i></b>', "h2"))
add(para(
    "Models of the form described by Equation (5) are conventionally trained by minimizing the cross-entropy "
    "between the model's predicted token distribution and the ground-truth target token at each decoding step, "
    "summed over a parallel training corpus:"
))
add(equation_row("L = &minus;&sum;<sub>(x,y)</sub> &sum;<sub>t=1</sub><super>T</super> log P(y<sub>t</sub> | y<sub>&lt;t</sub>, x; &theta;)", 6))
add(para(
    "where <i>&theta;</i> denotes the model's learned parameters. Equation (6) is presented here as the general "
    "training objective underlying pretrained neural machine translation models of the kind integrated into "
    "IndicBridge, including IndicTrans2 [7]; it is <b>not</b> an objective evaluated or optimized within this "
    "work, since IndicBridge performs inference exclusively against pretrained, publicly released model weights "
    "and does not conduct any training or fine-tuning of its own.", "body_noindent",
))

add(para('<b><i>F. Beam Search Decoding</i></b>', "h2"))
add(para(
    "At inference time, IndicBridge configures the IndicTrans2 decoder to perform beam search with a beam width "
    "of five, retaining, at each decoding step, the five highest-scoring partial sequences rather than committing "
    "greedily to the single highest-probability token at each step. The final output sequence is the completed "
    "beam with the highest cumulative sequence score. Where the system additionally reports a translation "
    "confidence value, as in the confidence-and-alternatives workflow, this score is computed from the primary "
    "beam's length-normalized log-probability, exponentiated into the interval (0, 1], and the remaining beams "
    "below the primary one are surfaced as alternative candidate translations rather than being discarded, "
    "subject to the reliability handling described in Section V-H."
))

add(para('<b><i>G. Cache Hit Ratio</i></b>', "h2"))
add(para(
    "The effectiveness of the translation cache introduced in Section V-G is characterized by its cache hit "
    "ratio, defined as the proportion of translation requests served from the cache rather than from model "
    "inference:"
))
add(equation_row("H = N<sub>cache</sub> / N<sub>total</sub>", 7))
add(para(
    "where <i>N</i><sub>cache</sub> denotes the number of requests served from the cache and "
    "<i>N</i><sub>total</sub> denotes the total number of translation requests processed over the same "
    "observation window. This quantity is tracked by the analytics module described in Section IV-D and is "
    "reported per evaluation run in Section IX where applicable.", "body_noindent",
))

add(para('<b><i>H. Average Response Time</i></b>', "h2"))
add(para(
    "Given a set of <i>N</i> observed request latencies <i>t</i><sub>1</sub>, &#8230;, <i>t<sub>N</sub></i>, "
    "measured from request submission to response completion, the average response time <i>t</i><sub>avg</sub> "
    "is defined as:"
))
add(equation_row("t<sub>avg</sub> = (1 / N) &sum;<sub>i=1</sub><super>N</super> t<sub>i</sub>", 8))
add(para(
    "Section IX additionally reports the 95th-percentile latency of the same observed distribution, denoted "
    "<i>t</i><sub>p95</sub>, corresponding to the smallest latency value at or below which 95 percent of the "
    "observed requests complete, providing a tail-latency figure that a mean-only summary would not capture.",
    "body_noindent",
))

add(para('<b><i>I. OCR Confidence Aggregation</i></b>', "h2"))
add(para(
    "EasyOCR reports an independent confidence score for each detected text region within an image. IndicBridge "
    "aggregates these per-region scores into a single overall OCR confidence value returned to the caller "
    "alongside the extracted text, computed as the mean of the per-region confidence scores over all <i>R</i> "
    "recognized regions in an image:"
))
add(equation_row("C<sub>OCR</sub> = (1 / R) &sum;<sub>j=1</sub><super>R</super> c<sub>j</sub>", 9))
add(para(
    "where <i>c<sub>j</sub></i> denotes the confidence reported by EasyOCR for the <i>j</i>-th recognized "
    "region. This aggregate value, rather than a per-region breakdown, is what is surfaced to the end user and "
    "is the value reported in the OCR evaluation of Section IX-C.", "body_noindent",
))

# =====================================================================
# VII. ALGORITHMS
# =====================================================================

add(heading("VII. ALGORITHMS"))

add(algo_box("Algorithm 1 Multilingual Text Translation", [
    "Input:  source text x, source language L_s (or AUTO),",
    "        target language L_t",
    "Output: translated text y, resolved source language",
    "",
    "Require: L_t is a supported language",
    " 1: validate x is non-empty and within max length",
    " 2: x_clean <- normalize_whitespace(x)",
    " 3: if L_s = AUTO then",
    " 4:     (L_s, confidence) <- DetectLanguage(x_clean)",
    " 5: end if",
    " 6: if L_s = L_t then return x_clean  (identity)",
    " 7: if Cache.contains(L_s, L_t, x_clean) then",
    " 8:     return Cache.get(L_s, L_t, x_clean)",
    " 9: end if",
    "10: direction <- RouteDirection(L_s, L_t)     [Alg. 2]",
    "11: if length(x_clean) > chunk_threshold then",
    "12:    chunks <- ChunkBySentence(x_clean)",
    "13:    y_chunks <- BatchTranslate(chunks, direction)",
    "14:    y <- Join(y_chunks)",
    "15: else",
    "16:    y <- Translate(x_clean, direction)",
    "17: end if",
    "18: Cache.set(L_s, L_t, x_clean, y)",
    "19: return y, L_s",
    "Ensure: y is a valid Unicode string in script of L_t",
]))

add(algo_box("Algorithm 2 Translation Direction Model Routing", [
    "Input:  resolved source language L_s, target L_t",
    "Output: model direction d in {EN_INDIC, INDIC_EN,",
    "        INDIC_INDIC}",
    "",
    " 1: if L_s = \"en\" then d <- EN_INDIC",
    " 2: else if L_t = \"en\" then d <- INDIC_EN",
    " 3: else d <- INDIC_INDIC",
    " 4: end if",
    " 5: if d not in LoadedModels then",
    " 6:     LoadedModels[d] <- LoadModel(d)  [lazy, Sec. V-C]",
    " 7: end if",
    " 8: return LoadedModels[d]",
]))

add(algo_box("Algorithm 3 Speech Translation", [
    "Input:  audio file a, source L_s (or AUTO), target L_t",
    "Output: transcribed text, translated text, audio",
    "",
    " 1: validate duration(a) <= max_audio_seconds",
    " 2: (text_src, L_s_detected) <- Whisper.Transcribe(a)",
    " 3: if L_s = AUTO then L_s <- L_s_detected",
    " 4: text_tgt <- Translate(text_src, L_s, L_t)  [Alg. 1]",
    " 5: if TokenizedInput(text_tgt, L_t) is empty then",
    " 6:     raise NoSynthesizableTextError(L_t)",
    " 7: end if",
    " 8: audio_out <- MMS_TTS.Synthesize(text_tgt, L_t)",
    " 9: return text_src, text_tgt, audio_out",
]))

add(algo_box("Algorithm 4 OCR-Based Translation", [
    "Input:  image file i, source L_s, target L_t",
    "Output: extracted text, OCR confidence, translation",
    "",
    " 1: regions <- EasyOCR.Detect(i, L_s)",
    " 2: if regions is empty then raise NoTextDetectedError",
    " 3: text_extracted <- ConcatenateInReadingOrder(regions)",
    " 4: C_OCR <- Mean(confidence(r) for r in regions)  [Eq.9]",
    " 5: text_tgt <- Translate(text_extracted, L_s, L_t) [Alg.1]",
    " 6: return text_extracted, C_OCR, text_tgt",
]))

add(algo_box("Algorithm 5 Document Translation", [
    "Input:  file f, format in {TXT, DOCX, PDF}, L_s, L_t",
    "Output: reconstructed translated document",
    "",
    " 1: paragraphs <- ExtractParagraphs(f, format)",
    " 2: translated <- empty list",
    " 3: for each p in paragraphs do",
    " 4:   if length(p) > chunk_threshold then",
    " 5:     segments <- ChunkBySentence(p)",
    " 6:     t_seg <- [Translate(s,L_s,L_t) for s in segments]",
    " 7:     translated.append(Join(t_seg))",
    " 8:   else",
    " 9:     translated.append(Translate(p, L_s, L_t))",
    "10:   end if",
    "11: end for",
    "12: font <- SelectUnicodeFont(L_t)",
    "13: doc_out <- Reconstruct(translated, format, font)",
    "14: return doc_out",
]))

add(algo_box("Algorithm 6 Bounded Safe Postprocessing", [
    "Input:  decoded tokens d, target L_t, timeout T",
    "Output: postprocessed text, or TranslationError",
    "",
    "Require: pipeline lock is held by the calling request",
    " 1: acquire pipeline lock                    [Sec. V-H]",
    " 2: submit PreprocessTask(x,L_s,L_t) to worker process",
    " 3: wait up to T seconds for preprocessing result",
    " 4: if timeout then",
    " 5:    terminate worker; join; discard pool",
    " 6:    release pipeline lock",
    " 7:    raise TranslationError(\"timed out\")",
    " 8: end if",
    " 9: run IndicTrans2 inference in main process",
    "10: submit PostprocessTask(d, L_t) to worker process",
    "11: wait up to T seconds for postprocessing result",
    "12: if timeout then",
    "13:    terminate worker; join; discard pool",
    "14:    release pipeline lock",
    "15:    raise TranslationError(\"timed out\")",
    "16: end if",
    "17: release pipeline lock",
    "18: return postprocessed text",
    "Ensure: no worker process remains alive after failure",
]))

# =====================================================================
# VIII. EXPERIMENTAL SETUP
# =====================================================================

add(heading("VIII. EXPERIMENTAL SETUP"))

add(para('<b><i>A. Hardware Environment</i></b>', "h2"))
add(para(
    "All functional, reliability, and performance evaluation reported in this paper was conducted on a single "
    "CPU-only development workstation; no GPU acceleration was used or is required by IndicBridge's inference "
    "pipeline as configured. Table III summarizes the verified hardware environment."
))
add(ieee_table(
    "EXPERIMENTAL HARDWARE ENVIRONMENT",
    ["Component", "Configuration"],
    [
        ["Compute device", "CPU only (no GPU/CUDA used)"],
        ["Operating system", "Windows 11"],
        ["Inference device setting", "device=auto, resolves to CPU when CUDA unavailable"],
        ["Deployment mode evaluated", "Single-process backend (dev server); also containerized"],
    ], [1.5, 2.7], "III",
))

add(para('<b><i>B. Software Environment</i></b>', "h2"))
add(para(
    "Table IV lists the principal software components and frameworks comprising the evaluated system, drawn "
    "directly from the project's dependency configuration."
))
add(ieee_table(
    "SOFTWARE AND FRAMEWORK CONFIGURATION",
    ["Layer", "Technology"],
    [
        ["Translation model runtime", "PyTorch [18], Hugging Face Transformers [19]"],
        ["Pre/postprocessing", "IndicTransToolkit, IndicNLP Library [27], Moses [28]"],
        ["Speech recognition", "Whisper (openai-whisper), \"base\" model size"],
        ["Speech synthesis", "Meta MMS-TTS (facebook/mms-tts-*) [21]"],
        ["OCR", "EasyOCR (CRAFT-based detection [20])"],
        ["Document parsing", "Format-specific TXT / DOCX / PDF extraction"],
        ["Backend API framework", "FastAPI (ASGI, Python)"],
        ["Frontend framework", "React 19, TypeScript, Tailwind CSS"],
        ["Persistence / status", "MongoDB (optional; graceful degradation)"],
        ["Containerization", "Docker, Docker Compose"],
    ], [1.6, 2.6], "IV",
))

add(para('<b><i>C. Model Configuration</i></b>', "h2"))
add(para(
    "Table V documents the three IndicTrans2 model directions integrated into IndicBridge, together with the "
    "shared inference configuration applied across all directions: a beam width of five, a maximum sequence "
    "length of 256 tokens, a translation cache capacity of 512 entries, and a chunking threshold of 300 "
    "characters."
))
add(ieee_table(
    "TRANSLATION MODEL CONFIGURATION",
    ["Model Direction", "IndicTrans2 Repository", "Purpose"],
    [
        ["English &#8594; Indic", "ai4bharat/indictrans2-en-indic-dist-200M", "English source into any of ten Indian languages"],
        ["Indic &#8594; English", "ai4bharat/indictrans2-indic-en-dist-200M", "Any of ten Indian languages into English"],
        ["Indic &#8594; Indic", "ai4bharat/indictrans2-indic-indic-dist-320M", "Direct inter-Indic translation, no English pivot"],
    ], [1.1, 2.0, 2.1], "V",
))

add(para('<b><i>D. Evaluation Procedure</i></b>', "h2"))
add(para(
    "The evaluation reported in Section IX was conducted in five stages. First, functional translation "
    "verification exercised four representative language pairs against the live backend to confirm correct "
    "end-to-end operation of the routing, preprocessing, inference, and postprocessing stages. Second, live "
    "multimodal verification exercised the speech-translation and OCR-translation workflows using genuine audio "
    "and image inputs rather than mocked service responses, with results confirmed both at the API level and "
    "through the deployed React web client, including inspection of browser console output and network request "
    "status. Third, a sequential reliability stress test issued 100 translation requests using distinct, "
    "non-repeating text for every request, specifically to prevent the translation cache from masking genuine "
    "model inference, while continuously sampling the backend process's thread count, child-process count, and "
    "resident memory. Fourth, concurrent-request evaluation issued batches of 5 and 10 simultaneous translation "
    "requests from independent client threads while polling the system health endpoint throughout, to assess "
    "whether concurrent load degraded availability or produced corrupted output. Fifth, regression verification "
    "re-executed the backend automated test suite and the frontend type-checking and production build after "
    "every architectural change, to confirm that the reliability modifications described in Section V-H did not "
    "alter existing functional behavior."
))

add(para('<b><i>E. Evaluation Metrics</i></b>', "h2"))
add(para(
    "The metrics reported in Section IX characterize functional correctness and operational reliability rather "
    "than translation quality in the sense of automatic adequacy or fluency metrics. Specifically, the "
    "evaluation reports: request success rate; failure count and timeout count, tracked as distinct outcomes; "
    "average and 95th-percentile response latency, as defined in Equation (8) and the accompanying percentile "
    "discussion in Section VI-H; thread-count and process-count stability, measured before and after each test "
    "as a direct indicator of the resource-leak behavior addressed in Section V-H; resident memory stability; "
    "and, for the OCR workflow specifically, the aggregate OCR confidence defined in Equation (9). Classical "
    "automatic translation-quality metrics such as BLEU [14], ROUGE [15], chrF [16], or COMET [17] were not "
    "computed in this evaluation, since doing so would require a held-out reference-translated corpus for the "
    "supported language pairs, which was not constructed as part of this work; these metrics are discussed in "
    "Section II and revisited as a direction for future evaluation in Section XIII, but no such score is "
    "reported or implied for IndicBridge in this paper."
))

# =====================================================================
# IX. RESULTS AND DISCUSSION
# =====================================================================

add(heading("IX. RESULTS AND DISCUSSION"))

add(para('<b><i>A. Translation Output Analysis</i></b>', "h2"))
add(para(
    "Table VI reports representative translation outputs obtained directly from the live backend for four "
    "verified language pairs, spanning all three model directions described in Section IV-C."
))
add(ieee_table(
    "REPRESENTATIVE MULTILINGUAL TRANSLATION OUTPUTS",
    ["Pair", "Direction", "Source Text", "Translated Output"],
    [
        ["English &#8594; Hindi", "EN_INDIC", "The weather is very nice today", "आज मौसम बहुत अच्छा है।"],
        ["Hindi &#8594; Tamil", "INDIC_INDIC", "धन्यवाद", "நன்றி."],
        ["Tamil &#8594; English", "INDIC_EN", "நன்றி", "Thank you"],
        ["Bengali &#8594; Telugu", "INDIC_INDIC", "আপনি কেমন আছেন?", "మీరు ఎలా ఉన్నారు?"],
    ], [1.3, 1.1, 1.7, 1.7], "VI",
))
add(para(
    "The outputs in Table VI confirm correct operation of all three routed model directions, including the "
    "direct Indic-to-Indic pathway exercised by the Hindi-to-Tamil and Bengali-to-Telugu pairs, which does not "
    "pivot through English. Each output was obtained through the live API rather than reconstructed from the "
    "underlying model documentation, and each was independently re-verified on a freshly restarted backend "
    "process following the reliability modifications described in Section V-H, confirming that those "
    "modifications did not alter translation correctness for these pairs.", "body_noindent",
))

add(para('<b><i>B. Speech Translation Results</i></b>', "h2"))
add(para(
    "The speech-translation workflow was verified using a genuine audio input rather than a mocked "
    "transcription or synthesis service. An English utterance, “Hello, how are you today? I hope you are "
    "doing well.”, synthesized to a WAV audio file, was submitted to the full speech-translation pipeline of "
    "Fig. 4. Whisper transcribed the audio verbatim as “Hello, how are you today? I hope you are doing "
    "well.”, correctly identifying the spoken language as English. The transcription was translated to "
    "<font name=\"Nirmala\">“नमस्ते, आज आप कैसे हैं? "
    "मुझे आशा है कि आप ठीक "
    "हैं।”</font>, and MMS-TTS synthesized this translation into a Hindi-language WAV file that "
    "was confirmed to be a valid, playable audio artifact, mono, 16-bit, sampled at 16 kHz, of approximately "
    "five seconds' duration, verified both through direct waveform-header inspection and through successful "
    "playback readiness within the browser's native audio element in the deployed web client. This result was "
    "reproduced identically through the React frontend, with the transcription, translation, and synthesized "
    "audio each displayed correctly and no errors present in the browser console or in backend logs during the "
    "request."
))

add(para('<b><i>C. OCR Translation Results</i></b>', "h2"))
add(para(
    "The OCR-translation workflow was verified using a rendered image containing the clearly legible English "
    "text “Welcome to India”. EasyOCR extracted the text as “Welcome India”, omitting the "
    "connective word “to”, an outcome consistent with ordinary recognition variability at the "
    "resolution and rendering used for the test image rather than an integration defect, and reported an "
    "aggregate OCR confidence, computed as in Equation (9), of approximately 93.5 percent. The extracted text "
    "was translated to <font name=\"Nirmala\">“भारत का स्वागत "
    "है।”</font>, and this result, including the extracted text, the reported confidence value, "
    "and the translated output, was confirmed identically through both the live backend API and the deployed "
    "React web client, with no errors present in the browser console or backend logs during the request."
))

add(para('<b><i>D. Reliability Stress Test</i></b>', "h2"))
add(para(
    "Table VII reports the outcome of the 100-request sequential reliability stress test described in Section "
    "VIII-D, conducted with distinct, non-repeating text on every request to guarantee genuine model inference "
    "rather than cache-served responses."
))
add(ieee_table(
    "100-REQUEST RELIABILITY STRESS TEST RESULTS",
    ["Metric", "Value"],
    [
        ["Requests issued", "100"],
        ["Successful requests", "100"],
        ["Failed requests", "0"],
        ["Timed-out requests", "0"],
        ["Initial thread count", "26"],
        ["Final thread count", "26"],
        ["Initial process count", "1"],
        ["Final process count", "1"],
        ["Initial resident memory", "2789.0 MB"],
        ["Final resident memory", "2786.0 MB"],
        ["Average response latency", "2.537 s"],
        ["95th-percentile latency", "2.674 s"],
    ], [2.0, 1.4], "VII",
))
add(para(
    "Every one of the 100 requests completed successfully, with zero failures and zero timeouts. Critically, "
    "the process count associated with the isolated preprocessing/postprocessing worker introduced in Section "
    "V-H remained at exactly one throughout the test, confirming that the process-based reliability "
    "architecture does not accumulate additional processes under sustained sequential load, and the thread "
    "count returned to its initial value of 26 at the conclusion of the test, in direct contrast to the "
    "unbounded thread accumulation, reaching 69 threads under repeated fault triggering, that motivated the "
    "redesign described in Section V-H. Resident memory remained effectively flat across the test, with the "
    "isolated worker process itself, measured separately, consuming approximately 248 MB, confirming that "
    "IndicTrans2 model weights, which occupy the majority of the process's memory footprint, are not duplicated "
    "into the worker process.", "body_noindent",
))

add(para('<b><i>E. Concurrent Request Evaluation</i></b>', "h2"))
add(para(
    "Concurrent-request evaluation issued batches of 5 and, subsequently, 10 simultaneous translation requests, "
    "each using distinct text, from independent client threads. In both batches, every request completed "
    "successfully, and the system health endpoint remained responsive throughout, answering every poll issued "
    "during the concurrent burst. Inspection of individual translated outputs confirmed that each response "
    "correctly corresponded to its own input, with no cross-request corruption of translated text, an outcome "
    "attributable to the pipeline lock described in Section V-H, which serializes each request's use of the "
    "shared preprocessing and postprocessing state rather than permitting concurrent requests to interleave "
    "against it. The process count associated with the isolated worker remained at one throughout both "
    "concurrent batches. The backend's request-handling thread count increased with concurrent load, a behavior "
    "attributable to the ASGI framework's own thread pool sizing for offloading synchronous work rather than to "
    "the reliability architecture of Section V-H, and this count was observed to plateau and, between "
    "successive bursts, partially recede, rather than increasing without bound across repeated bursts."
))

add(para('<b><i>F. System Health and Resource Analysis</i></b>', "h2"))
add(para(
    "Throughout evaluation, the system health endpoint consistently reported all three IndicTrans2 model "
    "directions as loaded, the translation engine as active, and the backend API as healthy. MongoDB, "
    "integrated as an optional infrastructure dependency for system-status reporting rather than as a "
    "requirement for translation functionality, was independently verified to connect successfully when "
    "available, and the health endpoint was confirmed to report MongoDB's status as a distinct, non-blocking "
    "field rather than allowing its unavailability to mark the entire system as unhealthy, consistent with the "
    "graceful-degradation requirement in Section III-C. The process-isolation mechanism of Section V-H was "
    "confirmed, through direct process inspection during the stress test of Section IX-D, to maintain exactly "
    "one auxiliary worker process at all times during normal operation, and was additionally confirmed, through "
    "deliberate reproduction of the original queue-imbalance fault in isolation, to terminate a genuinely hung "
    "worker process and recover with a fresh worker for the subsequent request, rather than requiring a full "
    "backend restart to clear the fault, as the original thread-based mechanism did."
))

add(para('<b><i>G. Discussion</i></b>', "h2"))
add(para(
    "The results reported above support several observations. First, the four representative language pairs in "
    "Table VI, together with the live speech and OCR results in Sections IX-B and IX-C, demonstrate that a "
    "single translation core, reached through a common preprocessing, routing, and postprocessing pathway, can "
    "serve text, speech, and image inputs correctly without modality-specific translation logic. Second, the "
    "availability of a dedicated Indic-to-Indic model direction, exercised by the Hindi-to-Tamil and "
    "Bengali-to-Telugu pairs, confirms that direct regional-language translation is both supported and "
    "functioning correctly within the evaluated system, avoiding the additional inference pass and compounded "
    "error that a forced English pivot would introduce. Third, CPU-only inference, while sufficient to complete "
    "all functional and reliability testing reported here, including a sustained 100-request sequential run with "
    "an average latency near 2.5 seconds per request, is measurably slower than GPU-accelerated inference would "
    "be expected to be, and this latency, together with the memory footprint of holding up to three model "
    "directions and one auxiliary Whisper and per-language MMS-TTS model concurrently, represents a practical "
    "constraint on deployment density discussed further in Section XII. Fourth, and most significantly for the "
    "reliability contribution of this work, the stress and concurrency results in Sections IX-D and IX-E "
    "demonstrate that the process-isolation and pipeline-locking architecture of Section V-H eliminates, under "
    "sustained real-inference load, the thread-accumulation failure mode that was empirically observed, at 69 "
    "leaked threads, under the original thread-based design, without requiring the IndicTrans2 models themselves "
    "to be duplicated or relocated out of the main process. This result is presented as an operational-"
    "reliability finding specific to the integration of a third-party inference library into a concurrently "
    "accessed service, rather than as a claim regarding the translation quality or architectural novelty of "
    "IndicTrans2 itself."
))

add(figures.fig7())
add(figures.fig8())
add(para(
    "Figures 7 and 8 present the stress-test outcomes of Table VII in graphical form. Figure 7 shows the "
    "complete absence of failed or timed-out requests across all 100 issued requests, all of which succeeded. "
    "Figure 8 presents thread count, process count, and resident memory as three separate panels rather than a "
    "single combined axis, since combining counts of threads and processes with a memory quantity measured in "
    "megabytes onto one axis would visually distort the relative scale of each measurement; each panel "
    "independently shows an initial and a final measurement that are effectively unchanged, directly supporting "
    "the absence-of-leak conclusion drawn in Section IX-D.", "body_noindent",
))

# =====================================================================
# X. COMPARATIVE ANALYSIS
# =====================================================================

add(heading("X. COMPARATIVE ANALYSIS"))
add(para(
    "Table VIII situates IndicBridge functionally alongside Google Translate, the broader IndicTrans2 model "
    "ecosystem released independently of this work, NLLB-based translation approaches, and MarianMT-based "
    "approaches. The comparison is restricted to functional and architectural coverage rather than translation "
    "accuracy, since no comparative accuracy evaluation across these systems was conducted as part of this "
    "work, and none of the accuracy figures publicly reported for these systems were obtained under a common, "
    "reproducible evaluation protocol that would support a fair ranking."
))
add(NextPageTemplate("FullWidth"))
add(PageBreak())
add(ieee_table(
    "FUNCTIONAL COMPARISON OF MULTILINGUAL TRANSLATION FRAMEWORKS",
    ["System", "Indic Focus", "Direct Indic-Indic", "Speech", "OCR", "Docs", "Self-Hosted", "Analytics", "Stress-Tested"],
    [
        ["Google Translate", "Partial (many langs.)", "Not documented", "Yes (product)", "Yes (product)", "Limited", "No (hosted)", "N/A", "Not documented"],
        ["IndicTrans2 ecosystem [7]", "Yes (22 langs.)", "Yes (dedicated model)", "No (model only)", "No", "No", "Weights only", "No", "Not documented"],
        ["NLLB-based [12]", "Partial (200+ langs.)", "Yes (single model)", "No (model only)", "No", "No", "Weights only", "No", "Not documented"],
        ["MarianMT-based [13]", "Depends on pair", "Depends on models", "No (toolkit)", "No", "No", "Toolkit only", "No", "Not documented"],
        ["IndicBridge (this work)", "Yes (10 langs.+En)", "Yes (routed model)", "Yes (Whisper+MMS)", "Yes (EasyOCR)", "Yes (TXT/DOCX/PDF)", "Yes (FastAPI, Docker)", "Yes", "Yes (Sec. IX-D/E)"],
    ], [1.5, 1.1, 1.2, 1.0, 0.7, 0.7, 1.1, 0.8, 1.1], "VIII", full_width=True,
))
add(para(
    "Table VIII indicates that the models underlying IndicTrans2, NLLB, and MarianMT are, in their released "
    "form, text-to-text translation components rather than complete multimodal services. Google Translate, as a "
    "hosted product, does expose speech and OCR functionality to end users, but its internal architecture, "
    "self-hosting option, and operational reliability characteristics are not publicly documented and are "
    "therefore marked accordingly rather than assumed. IndicBridge's distinguishing position in Table VIII is "
    "architectural rather than accuracy-based: it is the only entry in the table that combines a directly "
    "routed Indic-to-Indic translation model with speech, OCR, and document workflows behind a single "
    "self-hosted API, together with runtime analytics and a documented operational stress evaluation. This "
    "comparison should not be read as evidence that IndicBridge produces higher-quality translations than any "
    "listed system, a question this work does not evaluate.", "body_noindent",
))
add(NextPageTemplate("TwoCol"))
add(PageBreak())

# =====================================================================
# XI. APPLICATIONS
# =====================================================================

add(heading("XI. APPLICATIONS"))
add(para(
    "The multimodal architecture described in Sections IV and V is applicable to several practical settings in "
    "which Indian-language communication currently depends on manual translation or is simply unavailable. In "
    "education, the document- and text-translation workflows can support translation of instructional material "
    "between English and regional languages, and the speech-translation workflow can assist learners in "
    "converting spoken explanations across languages. In government and e-governance contexts, where official "
    "communication and public information are frequently published in English or in a single dominant regional "
    "language, the document-translation pipeline offers a mechanism for producing regional-language versions of "
    "forms, notices, and informational material without manual re-typing, while OCR-based translation extends "
    "this capability to scanned or photographed physical documents that are not available in machine-readable "
    "text form. In tourism and public information accessibility, the speech- and OCR-translation workflows are "
    "directly applicable to translating spoken queries and photographed signage, menus, or notices encountered "
    "by a traveler unfamiliar with the local language. For multilingual document processing more broadly, the "
    "ability to translate TXT, DOCX, and PDF files while preserving paragraph structure supports organizations "
    "that must maintain parallel-language versions of reports, manuals, or correspondence. Finally, the direct "
    "Indic-to-Indic translation pathway is of particular relevance to cross-regional communication within India "
    "itself, where two speakers of different regional languages, neither of whom may be fully comfortable in "
    "English, can be supported without a forced and error-compounding pivot through a third language."
))

# =====================================================================
# XII. LIMITATIONS
# =====================================================================

add(heading("XII. LIMITATIONS"))
add(para(
    "Several limitations of the evaluated system are acknowledged directly. Inference latency, measured at an "
    "average of approximately 2.5 seconds per request in Section IX-D, reflects CPU-only execution and would be "
    "expected to improve substantially under GPU acceleration, which was not evaluated in this work. The memory "
    "footprint associated with holding up to three IndicTrans2 model directions, a Whisper model, and multiple "
    "per-language MMS-TTS models resident in memory simultaneously is non-trivial, and constrains the deployment "
    "density achievable on a single host without careful model-loading strategy. The pipeline lock introduced in "
    "Section V-H, while eliminating the specific correctness and reliability defects described there, serializes "
    "translation inference across concurrent requests by design, so that concurrent throughput under sustained "
    "load is bounded by single-request latency rather than by available parallel compute; this is a deliberate "
    "reliability-correctness trade-off rather than an oversight, but it is a genuine constraint on throughput "
    "under heavy simultaneous demand. EasyOCR's supported-language subset within IndicBridge, covering seven of "
    "the eleven languages supported by the translation core, is narrower than the full translation language "
    "scope, limiting OCR-based translation for the remaining four languages until recognition models for those "
    "scripts are integrated. Whisper's transcription quality, as with any automatic speech recognition system, "
    "varies with audio quality, speaker accent, and background noise, none of which were systematically varied "
    "in the evaluation reported here, which used a single synthesized utterance under clean audio conditions. "
    "Translation quality itself was not evaluated using automatic metrics such as BLEU, chrF, or COMET, nor "
    "through human evaluation, in this work, and the confidence and alternative-translation features described "
    "in Section V-F report a beam-search-derived confidence score rather than an independently validated "
    "correctness estimate. Finally, the evaluated deployment is a local, single-host configuration; distributed "
    "or cloud-native deployment characteristics, including behavior under load substantially exceeding the "
    "concurrency levels evaluated in Section IX-E, were not assessed."
))

# =====================================================================
# XIII. FUTURE WORK
# =====================================================================

add(heading("XIII. FUTURE WORK"))
add(para(
    "Several directions for extending this work follow directly from the limitations identified in Section XII. "
    "GPU-accelerated inference is a natural next step for reducing per-request latency, and could be "
    "complemented by model quantization or export to an inference-optimized runtime such as ONNX Runtime to "
    "reduce both latency and memory footprint without requiring GPU hardware. Model distillation, applied to "
    "the already-distilled IndicTrans2 checkpoints integrated in this work, may further reduce inference cost "
    "for resource-constrained deployment. Extending OCR-supported language coverage to the four languages "
    "currently unsupported by EasyOCR within the pipeline, and broadening dialect coverage beyond the standard "
    "registers currently modeled by IndicTrans2, would extend the practical reach of the system. A streaming "
    "variant of the speech-translation pipeline, incrementally transcribing and translating audio rather than "
    "requiring a complete utterance before processing begins, would reduce perceived latency for conversational "
    "use. A mobile or offline-capable client, potentially relying on quantized or distilled models running "
    "on-device, would extend applicability to settings with limited or intermittent connectivity. Rigorous "
    "translation-quality evaluation using automatic metrics such as BLEU [14], chrF [16], and COMET [17] against "
    "held-out reference-translated corpora for the supported language pairs, together with structured human "
    "evaluation, is identified as a priority extension not undertaken in this work, since the evaluation "
    "reported in Section IX is intentionally scoped to functional correctness and operational reliability "
    "rather than translation adequacy. Finally, cloud-native, horizontally distributed deployment of the "
    "reliability architecture described in Section V-H, including distributed variants of the process-isolation "
    "and caching mechanisms across multiple backend instances, would extend the concurrency evaluation of "
    "Section IX-E to substantially larger simultaneous request volumes than were exercised in this work."
))

# =====================================================================
# XIV. CONCLUSION
# =====================================================================

add(heading("XIV. CONCLUSION"))
add(para(
    "This paper presented IndicBridge, a multimodal translation framework that integrates the pretrained "
    "IndicTrans2 model family into a unified service supporting text, speech, document, and image translation "
    "for English and ten Indian regional languages. Rather than proposing a new translation model or training "
    "procedure, this work addressed the engineering problem of operating an existing, high-quality multilingual "
    "neural machine translation system reliably and consistently across heterogeneous input modalities, through "
    "a layered architecture in which a single translation core, comprising language detection, script-aware "
    "preprocessing, direction-based model routing among English-to-Indic, Indic-to-English, and Indic-to-Indic "
    "pretrained models, and postprocessing, is shared by dedicated speech, OCR, and document workflows built "
    "respectively on Whisper, MMS-TTS, and EasyOCR. A central contribution of this work is the identification "
    "and resolution of a genuine reliability defect in the inference pipeline, arising from an internal, "
    "unbounded queuing mechanism within a third-party postprocessing library combined with an imbalanced "
    "calling pattern in an auxiliary code path, which was found to accumulate up to 69 leaked threads under "
    "repeated triggering and to degrade the availability of otherwise unrelated requests. The resulting "
    "process-isolated, lock-serialized reliability architecture was validated through a controlled 100-request "
    "sequential stress test using non-cached, genuinely re-computed translations, achieving 100 successful "
    "requests with zero failures and zero timeouts while maintaining a constant worker-process count and a "
    "stable thread count, and was further validated under concurrent load of 5 and 10 simultaneous requests "
    "without loss of output integrity or service availability. Representative translation outputs across all "
    "three model directions, together with live, non-mocked verification of the speech- and OCR-translation "
    "workflows, confirmed correct end-to-end functional behavior of the integrated system. Collectively, these "
    "results support the conclusion that the principal contribution of IndicBridge lies not in the translation "
    "model itself, which is adopted from AI4Bharat's IndicTrans2 release without modification, but in the "
    "systematic multimodal integration and reliability engineering required to operate it as a dependable, "
    "extensible translation service."
))

# =====================================================================
# REFERENCES
# =====================================================================

add(heading("REFERENCES"))

_refs = [
"P. F. Brown, S. A. Della Pietra, V. J. Della Pietra, and R. L. Mercer, “The mathematics of statistical machine translation: Parameter estimation,” <i>Computational Linguistics</i>, vol. 19, no. 2, pp. 263&ndash;311, 1993.",
"I. Sutskever, O. Vinyals, and Q. V. Le, “Sequence to sequence learning with neural networks,” in <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, 2014, pp. 3104&ndash;3112.",
"D. Bahdanau, K. Cho, and Y. Bengio, “Neural machine translation by jointly learning to align and translate,” in <i>Proc. International Conference on Learning Representations (ICLR)</i>, 2015.",
"A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, and I. Polosukhin, “Attention is all you need,” in <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, 2017, pp. 5998&ndash;6008.",
"M. Johnson, M. Schuster, Q. V. Le, M. Krikun, Y. Wu, Z. Chen, N. Thorat, F. Viégas, M. Wattenberg, G. Corrado, M. Hughes, and J. Dean, “Google's multilingual neural machine translation system: Enabling zero-shot translation,” <i>Transactions of the Association for Computational Linguistics (TACL)</i>, vol. 5, pp. 339&ndash;351, 2017.",
"G. Ramesh, S. Doddapaneni, A. Bheemaraj, M. Jobanputra, R. AK, A. Sharma, S. Sahoo, H. Diddee, D. J, K. Kakwani, N. Kumar, A. Pradeep, S. Nagaraj, K. Deepak, V. Raghavan, A. Kunchukuttan, P. Kumar, and M. M. Khapra, “Samanantar: The largest parallel corpus collection for Indic languages,” <i>Transactions of the Association for Computational Linguistics (TACL)</i>, vol. 10, pp. 145&ndash;162, 2022.",
"J. Gala, P. A. Chitale, R. AK, S. Doddapaneni, V. Gumma, A. Kumar, J. Nawale, A. Sujatha, R. Puduppully, V. Raghavan, P. Kumar, M. M. Khapra, R. Dabre, and A. Kunchukuttan, “IndicTrans2: Towards high-quality and accessible machine translation models for all 22 scheduled Indian languages,” <i>Transactions on Machine Learning Research (TMLR)</i>, 2023.",
"A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, “Robust speech recognition via large-scale weak supervision,” in <i>Proc. International Conference on Machine Learning (ICML)</i>, 2023, pp. 28492&ndash;28518.",
"R. Sennrich, B. Haddow, and A. Birch, “Neural machine translation of rare words with subword units,” in <i>Proc. 54th Annual Meeting of the Association for Computational Linguistics (ACL)</i>, 2016, pp. 1715&ndash;1725.",
"T. Kudo and J. Richardson, “SentencePiece: A simple and language independent subword tokenizer and detokenizer for neural text processing,” in <i>Proc. EMNLP: System Demonstrations</i>, 2018, pp. 66&ndash;71.",
"J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, “BERT: Pre-training of deep bidirectional transformers for language understanding,” in <i>Proc. NAACL</i>, 2019, pp. 4171&ndash;4186.",
"NLLB Team, M. R. Costa-jussà, J. Cross, O. Çelebi, M. Elbayad, K. Heafield, K. Heffernan, E. Kalbassi, J. Lam, D. Licht, J. Maillard, A. Sun, S. Wang, G. Wenzek, A. Youngblood, B. Akula, L. Barrault, G. M. Gonzalez, P. Hansanti, J. Hoffman, S. Jarrett, K. R. Sadagopan, D. Rowe, S. Spruit, C. Tran, P. Andrews, N. F. Ayan, S. Bhosale, S. Edunov, A. Fan, C. Gao, V. Goswami, F. Guzmán, P. Koehn, A. Mourachko, C. Ropers, S. Saleem, H. Schwenk, and J. Wang, “No language left behind: Scaling human-centered machine translation,” <i>arXiv preprint arXiv:2207.04672</i>, 2022.",
"M. Junczys-Dowmunt, R. Grundkiewicz, T. Dwojak, H. Hoang, K. Heafield, T. Neckermann, F. Seide, U. Germann, A. Fikri Aji, N. Bogoychev, A. F. T. Martins, and A. Birch, “Marian: Fast neural machine translation in C++,” in <i>Proc. ACL: System Demonstrations</i>, 2018, pp. 116&ndash;121.",
"K. Papineni, S. Roukos, T. Ward, and W.-J. Zhu, “BLEU: A method for automatic evaluation of machine translation,” in <i>Proc. 40th Annual Meeting of the Association for Computational Linguistics (ACL)</i>, 2002, pp. 311&ndash;318.",
"C.-Y. Lin, “ROUGE: A package for automatic evaluation of summaries,” in <i>Text Summarization Branches Out: Proc. ACL Workshop</i>, 2004, pp. 74&ndash;81.",
"M. Popović, “chrF: Character n-gram F-score for automatic MT evaluation,” in <i>Proc. Tenth Workshop on Statistical Machine Translation (WMT)</i>, 2015, pp. 392&ndash;395.",
"R. Rei, C. Stewart, A. C. Farinha, and A. Lavie, “COMET: A neural framework for MT evaluation,” in <i>Proc. Conference on Empirical Methods in Natural Language Processing (EMNLP)</i>, 2020, pp. 2685&ndash;2702.",
"A. Paszke, S. Gross, F. Massa, A. Lerer, J. Bradbury, G. Chanan, T. Killeen, Z. Lin, N. Gimelshein, L. Antiga, A. Desmaison, A. Köpf, E. Yang, Z. DeVito, M. Raison, A. Tejani, S. Chilamkurthy, B. Steiner, L. Fang, J. Bai, and S. Chintala, “PyTorch: An imperative style, high-performance deep learning library,” in <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, 2019, pp. 8026&ndash;8037.",
"T. Wolf, L. Debut, V. Sanh, J. Chaumond, C. Delangue, A. Moi, P. Cistac, T. Rault, R. Louf, M. Funtowicz, J. Davison, S. Shleifer, P. von Platen, C. Ma, Y. Jernite, J. Plu, C. Xu, T. Le Scao, S. Gugger, M. Drame, Q. Lhoest, and A. M. Rush, “Transformers: State-of-the-art natural language processing,” in <i>Proc. EMNLP: System Demonstrations</i>, 2020, pp. 38&ndash;45.",
"Y. Baek, B. Lee, D. Han, S. Yun, and H. Lee, “Character region awareness for text detection,” in <i>Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)</i>, 2019, pp. 9365&ndash;9374.",
"V. Pratap, A. Tjandra, B. Shi, P. Tomasello, A. Babu, S. Kundu, A. Elkahky, Z. Ni, A. Vyas, M. Fazel-Zarandi, A. Baevski, Y. Adi, X. Zhang, W.-N. Hsu, A. Conneau, and M. Auli, “Scaling speech technology to 1,000+ languages,” <i>arXiv preprint arXiv:2305.13516</i>, 2023.",
"M. T. Nygard, <i>Release It!: Design and Deploy Production-Ready Software</i>, 2nd ed. Raleigh, NC, USA: Pragmatic Bookshelf, 2018.",
"J. Gehring, M. Auli, D. Grangier, D. Yarats, and Y. N. Dauphin, “Convolutional sequence to sequence learning,” in <i>Proc. International Conference on Machine Learning (ICML)</i>, 2017, pp. 1243&ndash;1252.",
"G. Klein, Y. Kim, Y. Deng, J. Senellart, and A. M. Rush, “OpenNMT: Open-source toolkit for neural machine translation,” in <i>Proc. ACL: System Demonstrations</i>, 2017, pp. 67&ndash;72.",
"A. Fan, S. Bhosale, H. Schwenk, Z. Ma, A. El-Kishky, S. Goyal, M. Baines, O. Celebi, G. Wenzek, V. Chaudhary, N. Goyal, T. Birch, V. Liptchinsky, S. Edunov, E. Grave, M. Auli, and A. Joulin, “Beyond English-centric multilingual machine translation,” <i>Journal of Machine Learning Research (JMLR)</i>, vol. 22, no. 107, pp. 1&ndash;48, 2021.",
"M. Artetxe and H. Schwenk, “Massively multilingual sentence embeddings for zero-shot cross-lingual transfer and beyond,” <i>Transactions of the Association for Computational Linguistics (TACL)</i>, vol. 7, pp. 597&ndash;610, 2019.",
"A. Kunchukuttan, “The IndicNLP library,” 2020. [Online]. Available: https://github.com/anoopkunchukuttan/indic_nlp_library",
"P. Koehn, H. Hoang, A. Birch, C. Callison-Burch, M. Federico, N. Bertoldi, B. Cowan, W. Shen, C. Moran, R. Zens, C. Dyer, O. Bojar, A. Constantin, and E. Herbst, “Moses: Open source toolkit for statistical machine translation,” in <i>Proc. ACL: Demo and Poster Sessions</i>, 2007, pp. 177&ndash;180.",
]

for i, r in enumerate(_refs, start=1):
    add(Paragraph(f"[{i}]&nbsp;&nbsp;{r}", styles["ref"]))

print("All sections done, story length:", len(S))

if __name__ == "__main__":
    doc = build_doc(OUT)
    doc.build(S)
    print("PDF built at", OUT)




