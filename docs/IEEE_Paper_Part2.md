## V. METHODOLOGY

### A. Translation Input Processing

Every translation request, irrespective of the modality through which it originates, is subjected to a common input-processing stage before reaching the model. Input validation first rejects empty or whitespace-only text, using an explicit non-empty check, and enforces a maximum input length of 5,000 characters, beyond which a request is rejected rather than silently truncated. Accepted text then passes through a whitespace and sentence-boundary cleaning step that collapses redundant whitespace while preserving sentence structure. Text exceeding a configured chunk threshold of 300 characters is split at sentence boundaries into smaller segments prior to inference, since the underlying model imposes a bounded maximum sequence length; the resulting segments are translated as a batch and their outputs are subsequently rejoined, allowing the system to translate paragraph-length input without truncation while keeping any single inference call within the model's effective context budget. Automatic language detection, described in Section V-B, is invoked at this stage whenever the caller specifies an automatic-detection source language rather than an explicit one.

### B. Language Identification

When the source language is not explicitly supplied, IndicBridge performs automatic language identification on the input text prior to translation. The detected language, together with its confidence score, is logged and returned to the caller alongside the translation result, distinguishing a user-specified source language from one obtained through automatic detection so that downstream consumers, including the web client's confidence display, can present this distinction transparently rather than presenting a guess as though it were user intent.

### C. IndicTrans2 Model Integration

The translation core of IndicBridge is built entirely on the pretrained IndicTrans2 model family released by AI4Bharat [7]; no model weights are trained, fine-tuned, or otherwise modified as part of this work. IndicTrans2 is distributed as three separate distilled Transformer models, each specialized for one translation direction: an English-to-Indic model, an Indic-to-English model, and an Indic-to-Indic model. IndicBridge integrates all three directly from their published Hugging Face model repositories using the Hugging Face Transformers library [19] for model loading, tokenization, and autoregressive generation, and the PyTorch runtime [18] as the underlying tensor-computation framework. Each model direction is loaded lazily: no model is loaded into memory until the first request requiring that direction is received, after which the loaded model, its tokenizer, and its resolved compute device are cached in a process-wide singleton and reused for every subsequent request in that direction. In parallel with lazy loading, downloaded model weights are cached to a dedicated local directory on disk, keyed by translation direction, so that only the first invocation of the application incurs a network download; every subsequent process start loads the corresponding model directly from local storage. This combination of lazy loading and disk-level caching allows the system to avoid the memory cost of holding all three model directions in memory simultaneously until they are actually needed, while avoiding repeated network transfer of multi-hundred-megabyte model weights on every process restart.

### D. Text Preprocessing

Prior to tokenization, source text is passed through IndicTransToolkit's `IndicProcessor`, the preprocessing and postprocessing companion library published alongside IndicTrans2. Preprocessing performs punctuation normalization, numeral normalization, and masking of entities such as URLs, email addresses, and numeric expressions behind placeholder tokens so that these entities pass through translation unmodified rather than being altered by the model. For Indic-script input, preprocessing additionally applies script-aware tokenization and, where required, transliteration into a canonical intermediate representation, using components from the IndicNLP library [27] and the Moses tokenizer [28] internally within IndicTransToolkit. For English input, tokenization instead follows the standard Moses tokenization convention. The output of this stage is a script- and direction-tagged token sequence suitable for the IndicTrans2 tokenizer.

### E. Transformer-Based Translation

IndicTrans2, in common with the broader family of models descending from the original Transformer proposal [4], is an encoder-decoder network in which self-attention layers allow every position in a sequence to attend to every other position, rather than processing the sequence strictly left to right as earlier recurrent architectures did. The encoder consumes the preprocessed, tokenized source sequence and produces a contextual representation for each source token, informed by the entire sequence through stacked self-attention and feed-forward layers. The decoder then generates the target sequence autoregressively, producing one token at a time, at each step attending both to the previously generated target tokens and to the encoder's source representation through cross-attention, following the architecture established for encoder-decoder attention models [3], [4]. Because the underlying model in this work is used exclusively for inference, IndicBridge does not alter this architecture; it configures autoregressive decoding using beam search with five beams, as specified in Section VIII-C, rather than greedy decoding, so that the decoder retains and compares multiple candidate continuations at each step and outputs the highest-scoring complete sequence at the end of decoding.

### F. Postprocessing and Context Reconstruction

The token sequence produced by the decoder is first detokenized by the Hugging Face tokenizer associated with the active model direction. The resulting text then passes through IndicTransToolkit's postprocessing stage, which reverses the transformations applied during preprocessing: masked entities are restored from their placeholder tokens to their original surface form, script-specific normalization is reapplied where necessary, for example correcting known Perso-Arabic script artifacts, and, for Indic-script targets, the intermediate representation is transliterated back into the target language's native script before a final detokenization step reconstructs natural word and sentence spacing. When a long input was split into multiple chunks prior to inference, the corresponding translated chunks are rejoined in their original order once each has been individually postprocessed, reconstructing a single translated output whose paragraph structure mirrors that of the source input. The final text is Unicode-normalized before being returned to the caller, ensuring consistent rendering of the target language's script across client platforms.

### G. Translation Cache

Repeated requests for an identical (source text, source language, target language) tuple are served from an in-memory translation cache rather than re-invoking the model. The cache is implemented as a bounded least-recently-used structure with a configured capacity of 512 entries; when the cache reaches capacity, the least recently accessed entry is evicted to accommodate a new one. A cache hit bypasses model inference entirely, returning the previously computed translation with a reported processing time of zero and an explicit cache-hit indicator in the response, as illustrated in the cache-hit branch of Fig. 2. This mechanism is particularly effective for the batch and demonstration workloads exercised during evaluation, in which identical language pairs and phrases recur, and it also serves the practical purpose of isolating genuine inference latency from cache-serving latency when interpreting the timing results reported in Section IX.

### H. Reliability and Concurrency Handling

Operating IndicTrans2 inference as a long-running, concurrently accessed service exposed a reliability defect that is not evident from single-request testing and is treated in this work as a primary engineering contribution rather than as an implementation detail. IndicTransToolkit's `IndicProcessor` communicates masking information between its preprocessing and postprocessing calls through an internal, unbounded queue: each preprocessing call enqueues one entry per input sentence, and each postprocessing call dequeues one entry per sentence it is asked to restore, with the dequeue operation blocking indefinitely if no entry is available. Investigation of the inference pipeline established that an auxiliary code path generating alternative translation candidates for the confidence-and-alternatives feature invoked postprocessing once per candidate beam width while invoking preprocessing only once for the same request, producing an imbalance between the number of enqueue and dequeue operations. Whenever this imbalance occurred, the corresponding postprocessing call blocked permanently, and because the pipeline's original timeout mechanism bounded this call using a thread pool, the calling thread could be released from waiting on the timeout, but the underlying worker thread itself could not be terminated, since a running thread cannot be forcibly stopped by another thread in the CPython runtime. Each such occurrence therefore leaked one permanently blocked thread. Empirical investigation of a running instance of the system, conducted after repeated exercising of this code path, found sixty-nine live threads within a single backend worker process, a level of accumulation sufficient to exhaust available CPU scheduling capacity and cause unrelated, otherwise well-formed translation requests to exceed their own timeout budgets, manifesting externally as sporadic translation failures with no apparent relationship to input content.

The reliability architecture adopted to address this defect combines two complementary measures. First, the auxiliary alternative-candidate code path was restructured so that every postprocessing invocation is paired with its own preceding preprocessing invocation for the same request, restoring a strict one-to-one correspondence between enqueue and dequeue operations and eliminating the specific imbalance identified above. Second, and more generally, the preprocessing and postprocessing calls into the shared `IndicProcessor` instance were moved out of the request-handling thread and into a dedicated, persistent worker process, isolated from the main application process using Python's `multiprocessing` module configured with the `spawn` start method for cross-platform compatibility, including Windows, where the alternative `fork` start method is unavailable. Every call into this worker process is bounded by an explicit timeout; should a call fail to return within its allotted time, for any reason, the worker process is terminated outright and, if still alive following termination, forcibly killed, after which the process pool is discarded and transparently recreated for the next request. Because process termination, unlike thread termination, is enforced by the operating system rather than requested cooperatively, this mechanism can reclaim a hung worker regardless of what it is doing internally, closing the specific failure mode by which the original thread-based design accumulated unrecoverable state. A dedicated lock further serializes the full sequence of preprocessing, model inference, and postprocessing for a single logical translation request, preventing two concurrent requests from interleaving their use of the shared processor state in a way that could misattribute one request's masked-entity data to another. The IndicTrans2 model weights themselves remain resident in the main application process throughout, since only the lightweight, model-free text-processing step is isolated into the worker process; this preserves the lazy-singleton loading and reuse behavior described in Section V-C and avoids duplicating multi-gigabyte model memory across processes. Section IX reports the outcome of stress and concurrency testing conducted against this architecture.

---

**Fig. 3.** Process-isolated reliability architecture for bounded translation postprocessing.

```mermaid
flowchart TD
    A["FastAPI Request"] --> B["Translation Service"]
    B --> C["Pipeline Lock (Acquire)"]
    C --> D["Preprocessing (Isolated Worker Process)"]
    D --> E["IndicTrans2 Inference (Main Process, Model Resident)"]
    E --> F["Postprocessing (Isolated Worker Process)"]
    F --> G{"Worker Outcome"}
    G -- "Success" --> H["Return Translated Output"]
    G -- "Timeout / Failure" --> I["Terminate Worker Process"]
    I --> J["Join and Verify Termination"]
    J --> K["Discard and Recreate Worker Pool"]
    K --> L["Raise Controlled Translation Error"]
    H --> M["Pipeline Lock (Release)"]
    L --> M
```

Figure 3 depicts the reliability architecture described in Section V-H as it applies to a single translation request. Following lock acquisition, which serializes access to the shared `IndicProcessor` state across concurrent requests, the pipeline invokes preprocessing and postprocessing in the isolated worker process, while model inference itself is executed in the main process, where the IndicTrans2 weights are resident, consistent with the lazy-singleton loading strategy of Section V-C. The diagram's branching point represents the two possible outcomes of a call into the isolated worker: on success, the translated output proceeds directly to the caller; on timeout or failure, the worker process is terminated, its termination is confirmed through a join operation, the worker pool is discarded and will be transparently recreated on the next request, and a controlled, sanitized translation error is returned to the caller rather than propagating an internal exception or allowing the request to hang. In both outcomes, the pipeline lock is released once the sequence completes, permitting the next queued request to proceed.

### I. Speech Translation Pipeline

The speech-translation workflow accepts an uploaded audio file and produces a transcription, a translation, and a synthesized target-language audio response within a single request. Transcription is performed by Whisper [8], a Transformer-based automatic speech recognition model trained for robust multilingual and multitask transcription; IndicBridge loads a Whisper model of the "base" size, configured lazily in the same manner as the translation models, and additionally performs a duration check against the decoded audio prior to transcription to reject audio exceeding a configured maximum length with a clear error rather than incurring unbounded transcription time. The resulting transcription, together with Whisper's own detected source language when automatic detection is requested, is passed directly into the same text-translation pathway described in Sections V-A through V-H, so that speech translation reuses the identical preprocessing, model-routing, and postprocessing logic as direct text translation rather than maintaining a separate translation implementation. The translated text is then synthesized into speech using Meta's Massively Multilingual Speech text-to-speech models (MMS-TTS) [21], loaded per target language as a lazy singleton in the same pattern as the translation and transcription models; the resulting waveform is encoded as a WAV file and returned to the caller as base64-encoded audio alongside the transcription and translation text. During development of this pipeline, script-mismatched input, for example requesting synthesis of English-only text in a target language whose tokenizer recognizes none of the input characters, was found to produce a degenerate, empty tokenized input that caused the underlying synthesis model to fail with an unhandled internal error; this condition is now detected explicitly prior to invoking the synthesis model, and a controlled, descriptive error is raised in its place.

---

**Fig. 4.** End-to-end speech translation pipeline.

```mermaid
flowchart LR
    A["Audio Input (Upload)"] --> B["Duration Validation"]
    B --> C["Whisper Transcription"]
    C --> D["Transcribed Text"]
    D --> E["Shared Text Translation Pathway (Fig. 2)"]
    E --> F["Translated Text"]
    F --> G["MMS-TTS Synthesis"]
    G --> H["WAV Audio Encoding"]
    H --> I["Response: Transcription + Translation + Audio"]
```

Figure 4 traces the speech-translation workflow from audio ingestion to response assembly. Uploaded audio is first validated for duration before being passed to Whisper for transcription; the resulting text then enters the same translation pathway detailed in Fig. 2, rather than a modality-specific translation routine, before the translated text is synthesized into audio by MMS-TTS and encoded into a WAV response. All three transcription, translation, and synthesis stages are backed by independently loaded, lazily initialized models, and a failure in any single stage, for example the script-mismatch condition described above, is surfaced as a distinct, descriptive error rather than an opaque failure of the entire request.

### J. OCR-Based Image Translation

The OCR-translation workflow accepts an uploaded image and applies EasyOCR, an open-source text-detection and recognition toolkit whose text-detection stage is based on the Character Region Awareness for Text Detection (CRAFT) method [20], to extract text regions from the image. EasyOCR is configured with a restricted language subset in IndicBridge, covering English, Hindi, Tamil, Telugu, Kannada, Bengali, and Marathi; this subset is narrower than the eleven languages supported by the translation core itself, since it reflects the set of Indic scripts for which the underlying OCR engine provides trained recognition models, and the discrepancy is surfaced explicitly to the user through a dedicated OCR-supported-languages endpoint rather than being silently assumed. Extracted text regions are returned by EasyOCR together with a per-region confidence score; IndicBridge aggregates these regions into a single text block in reading order and reports an overall OCR confidence value alongside the extracted text, so that recognition uncertainty remains visible to the caller rather than being absorbed silently into the subsequent translation step. The aggregated extracted text is then passed to the shared text-translation pathway in the same manner as transcribed speech, again reusing the identical preprocessing, routing, and postprocessing logic described in Sections V-A through V-H.

---

**Fig. 5.** OCR-assisted image translation workflow.

```mermaid
flowchart LR
    A["Image Input (Upload)"] --> B["EasyOCR Text Detection (CRAFT-Based)"]
    B --> C["OCR Text Regions + Per-Region Confidence"]
    C --> D["Text Aggregation (Reading Order)"]
    D --> E["Overall OCR Confidence"]
    D --> F["Shared Text Translation Pathway (Fig. 2)"]
    F --> G["Translated Text"]
    E --> H["Response: Extracted Text + Confidence + Translation"]
    G --> H
```

Figure 5 illustrates the OCR-translation workflow. An uploaded image is processed by EasyOCR's detection and recognition components, yielding text regions and associated confidence scores that are aggregated in reading order into a single extracted text block; an overall confidence figure derived from this aggregation is retained alongside the text rather than discarded. The aggregated text is submitted to the shared translation pathway of Fig. 2, and the response returned to the caller combines the extracted text, its confidence, and its translation, allowing the client to present both the recognition and translation stages of the workflow rather than only the final translated output.

### K. Document Translation

The document-translation workflow accepts files in plain-text (TXT), Microsoft Word (DOCX), and Portable Document Format (PDF) form. For each format, a format-specific extraction step recovers the document's textual content while preserving its paragraph structure: plain-text files are read directly, DOCX files are parsed for their paragraph sequence, and PDF files have their text extracted page by page. Extracted paragraphs exceeding the chunking threshold described in Section V-A are split at sentence boundaries prior to translation in the same manner as any other long input, and each resulting segment is translated through the shared translation pathway before the translated segments are reassembled in their original paragraph order, so that the output document mirrors the structural layout of the source. For output formats requiring Indic-script rendering, the reconstruction step selects a Unicode font capable of rendering the target script, falling back to a default font with an explicit logged warning when no suitable Indic font is available in the deployment environment, rather than silently producing a document with unrenderable glyphs. The reconstructed, translated document is returned to the caller in the same file format as the input.

---

**Fig. 6.** Document extraction, translation, and reconstruction pipeline.

```mermaid
flowchart LR
    A["Document Input (TXT / DOCX / PDF)"] --> B["Format-Specific Text Extraction"]
    B --> C["Paragraph Structure Preservation"]
    C --> D["Long-Paragraph Chunking"]
    D --> E["Shared Text Translation Pathway (Fig. 2)"]
    E --> F["Translated Segment Reassembly"]
    F --> G["Indic Unicode Font Selection"]
    G --> H["Reconstructed Translated Document"]
```

Figure 6 depicts the document-translation pipeline. Following format-specific extraction and preservation of paragraph boundaries, paragraphs exceeding the chunking threshold are split prior to translation, each segment is translated through the pathway of Fig. 2, and translated segments are reassembled in original order. Document reconstruction additionally performs Unicode font selection appropriate to the target script before producing the final translated document, addressing a rendering concern that does not arise in plain-text or speech output but is necessary for correctly displaying Indic scripts within a reconstructed document file.

---

## VI. MATHEMATICAL FORMULATION

### A. Multilingual Translation Objective

As introduced in Section III-A, the translation task realized by IndicBridge is formalized as the selection of a target sequence *y* that maximizes the conditional probability of *y* given a source sequence *x*, a source language *L_s*, and a target language *L_t*:

<p align="center"><em>y*</em> = argmax<sub><em>y</em></sub> <em>P</em>(<em>y</em> | <em>x</em>, <em>L<sub>s</sub></em>, <em>L<sub>t</sub></em>)</p>
<p align="right">(1)</p>

This conditional distribution is realized by one of the three pretrained IndicTrans2 model directions selected according to the routing rule of Section IV-C, and Equation (1) is not learned or re-estimated at any point within IndicBridge; it is inherited from the pretrained model's own training.

### B. Scaled Dot-Product Attention

The self-attention mechanism underlying the Transformer architecture, and by inheritance IndicTrans2, computes attention weights over a set of key vectors for each query vector, and applies these weights to a corresponding set of value vectors:

<p align="center">Attention(<em>Q</em>, <em>K</em>, <em>V</em>) = softmax(<em>QK<sup>T</sup></em> / &radic;<em>d<sub>k</sub></em>) <em>V</em></p>
<p align="right">(2)</p>

Here, *Q*, *K*, and *V* denote the query, key, and value matrices respectively, each derived from the input representation through a learned linear projection, and *d_k* denotes the dimensionality of the key vectors. The scaling factor 1/√*d_k* counteracts the tendency of the dot product *QK^T* to grow large in magnitude as *d_k* increases, which would otherwise push the softmax function into regions of extremely small gradient [4].

### C. Multi-Head Attention

Rather than computing a single attention function, the Transformer computes attention in parallel across multiple learned projection subspaces, referred to as heads, and concatenates the result:

<p align="center">MultiHead(<em>Q</em>, <em>K</em>, <em>V</em>) = Concat(head<sub>1</sub>, &hellip;, head<sub>h</sub>) <em>W<sup>O</sup></em></p>
<p align="right">(3)</p>

<p align="center">where head<sub><em>i</em></sub> = Attention(<em>QW<sub>i</sub><sup>Q</sup></em>, <em>KW<sub>i</sub><sup>K</sup></em>, <em>VW<sub>i</sub><sup>V</sup></em>)</p>
<p align="right">(4)</p>

where *W_i^Q*, *W_i^K*, and *W_i^V* are per-head learned projection matrices and *W^O* is a learned output projection applied to the concatenated head outputs. This formulation allows the model to attend jointly to information from different representation subspaces at different sequence positions, a property Vaswani et al. identify as beneficial relative to a single attention head of equivalent total dimensionality [4].

### D. Autoregressive Translation Probability

The decoder factorizes the probability of the full target sequence *y* = (*y*₁, …, *y_T*) as a product of per-token conditional probabilities, each conditioned on all previously generated tokens and the source sequence:

<p align="center"><em>P</em>(<em>y</em> | <em>x</em>) = &prod;<sub><em>t</em>=1</sub><sup><em>T</em></sup> <em>P</em>(<em>y<sub>t</sub></em> | <em>y</em><sub>&lt;<em>t</em></sub>, <em>x</em>)</p>
<p align="right">(5)</p>

This factorization is the basis of autoregressive decoding as executed by IndicTrans2's decoder at inference time in IndicBridge, and, as discussed in Section VI-F, the search over candidate sequences under this factorization is carried out using beam search rather than exhaustive enumeration.

### E. Cross-Entropy Training Objective

Models of the form described by Equation (5) are conventionally trained by minimizing the cross-entropy between the model's predicted token distribution and the ground-truth target token at each decoding step, summed over a parallel training corpus:

<p align="center"><em>L</em> = &minus; &sum;<sub>(<em>x</em>,<em>y</em>)</sub> &sum;<sub><em>t</em>=1</sub><sup><em>T</em></sup> log <em>P</em>(<em>y<sub>t</sub></em> | <em>y</em><sub>&lt;<em>t</em></sub>, <em>x</em>; &theta;)</p>
<p align="right">(6)</p>

where *θ* denotes the model's learned parameters. Equation (6) is presented here as the general training objective underlying pretrained neural machine translation models of the kind integrated into IndicBridge, including IndicTrans2 [7]; it is not an objective evaluated or optimized within this work, since IndicBridge performs inference exclusively against pretrained, publicly released model weights and does not conduct any training or fine-tuning of its own.

### F. Beam Search Decoding

At inference time, IndicBridge configures the IndicTrans2 decoder to perform beam search with a beam width of five, retaining, at each decoding step, the five highest-scoring partial sequences under the length-considerations of the decoder rather than committing greedily to the single highest-probability token at each step. The final output sequence is the completed beam with the highest cumulative sequence score. Where the system additionally reports a translation confidence value, as in the confidence-and-alternatives workflow, this score is computed from the primary beam's length-normalized log-probability, exponentiated into the interval (0, 1], and the remaining beams below the primary one are surfaced as alternative candidate translations rather than being discarded, subject to the reliability handling described in Section V-H.

### G. Cache Hit Ratio

The effectiveness of the translation cache introduced in Section V-G is characterized by its cache hit ratio, defined as the proportion of translation requests served from the cache rather than from model inference:

<p align="center"><em>H</em> = <em>N</em><sub>cache</sub> / <em>N</em><sub>total</sub></p>
<p align="right">(7)</p>

where *N*<sub>cache</sub> denotes the number of requests served from the cache and *N*<sub>total</sub> denotes the total number of translation requests processed over the same observation window. This quantity is tracked by the analytics module described in Section IV-D and is reported per evaluation run in Section IX where applicable.

### H. Average Response Time

Given a set of *N* observed request latencies *t*₁, …, *t_N*, measured from request submission to response completion, the average response time is defined as:

<p align="center"><em>t&#772;</em> = (1 / <em>N</em>) &sum;<sub><em>i</em>=1</sub><sup><em>N</em></sup> <em>t<sub>i</sub></em></p>
<p align="right">(8)</p>

Section IX additionally reports the 95th-percentile latency of the same observed distribution, denoted *t*<sub>p95</sub>, corresponding to the smallest latency value at or below which 95 percent of the observed requests complete, providing a tail-latency figure that a mean-only summary would not capture.

### I. OCR Confidence Aggregation

EasyOCR reports an independent confidence score for each detected text region within an image. IndicBridge aggregates these per-region scores into a single overall OCR confidence value returned to the caller alongside the extracted text, computed as the mean of the per-region confidence scores over all *R* recognized regions in an image:

<p align="center"><em>C</em><sub>OCR</sub> = (1 / <em>R</em>) &sum;<sub><em>j</em>=1</sub><sup><em>R</em></sup> <em>c<sub>j</sub></em></p>
<p align="right">(9)</p>

where *c_j* denotes the confidence reported by EasyOCR for the *j*-th recognized region. This aggregate value, rather than a per-region breakdown, is what is surfaced to the end user and is the value reported in the OCR evaluation of Section IX-C.

---

## VII. ALGORITHMS

**Algorithm 1** Multilingual Text Translation

```
Input:  source text x, source language L_s (or AUTO), target language L_t
Output: translated text y, resolved source language, metadata

Require: L_t is a supported language
1: validate x is non-empty and within max length
2: x_clean <- normalize_whitespace(x)
3: if L_s = AUTO then
4:     (L_s, confidence) <- DetectLanguage(x_clean)
5: end if
6: if L_s = L_t then
7:     return x_clean as y (identity translation)
8: end if
9: if Cache.contains(L_s, L_t, x_clean) then
10:    return Cache.get(L_s, L_t, x_clean)
11: end if
12: direction <- RouteDirection(L_s, L_t)          // Algorithm 2
13: if length(x_clean) > chunk_threshold then
14:    chunks <- ChunkBySentence(x_clean)
15:    y_chunks <- BatchTranslate(chunks, direction)  // Sec. V-C..V-H
16:    y <- Join(y_chunks)
17: else
18:    y <- Translate(x_clean, direction)             // Sec. V-C..V-H
19: end if
20: Cache.set(L_s, L_t, x_clean, y)
21: return y, L_s, metadata
Ensure: y is a valid Unicode string in script of L_t
```

**Algorithm 2** Translation Direction Model Routing

```
Input:  resolved source language L_s, target language L_t
Output: model direction d in {EN_INDIC, INDIC_EN, INDIC_INDIC}

1: if L_s = "en" then
2:     d <- EN_INDIC
3: else if L_t = "en" then
4:     d <- INDIC_EN
5: else
6:     d <- INDIC_INDIC
7: end if
8: if d not in LoadedModels then
9:     LoadedModels[d] <- LoadModel(d)      // lazy singleton, Sec. V-C
10: end if
11: return LoadedModels[d]
```

**Algorithm 3** Speech Translation

```
Input:  audio file a, source language L_s (or AUTO), target language L_t
Output: transcribed text, translated text, synthesized audio

1: validate duration(a) <= max_audio_seconds
2: (text_src, L_s_detected) <- Whisper.Transcribe(a)
3: if L_s = AUTO then
4:     L_s <- L_s_detected
5: end if
6: text_tgt <- Translate(text_src, L_s, L_t)         // Algorithm 1
7: if TokenizedInput(text_tgt, L_t) is empty then
8:     raise NoSynthesizableTextError(L_t)
9: end if
10: audio_out <- MMS_TTS.Synthesize(text_tgt, L_t)
11: return text_src, text_tgt, audio_out
```

**Algorithm 4** OCR-Based Translation

```
Input:  image file i, source language L_s, target language L_t
Output: extracted text, OCR confidence, translated text

1: regions <- EasyOCR.Detect(i, L_s)
2: if regions is empty then
3:     raise NoTextDetectedError
4: end if
5: text_extracted <- ConcatenateInReadingOrder(regions)
6: C_OCR <- Mean(confidence(r) for r in regions)      // Eq. (9)
7: text_tgt <- Translate(text_extracted, L_s, L_t)     // Algorithm 1
8: return text_extracted, C_OCR, text_tgt
```

**Algorithm 5** Document Translation

```
Input:  document file f, format in {TXT, DOCX, PDF}, L_s, L_t
Output: reconstructed translated document

1: paragraphs <- ExtractParagraphs(f, format)
2: translated <- empty list
3: for each p in paragraphs do
4:     if length(p) > chunk_threshold then
5:         segments <- ChunkBySentence(p)
6:         t_segments <- [Translate(s, L_s, L_t) for s in segments]  // Alg. 1
7:         translated.append(Join(t_segments))
8:     else
9:         translated.append(Translate(p, L_s, L_t))                // Alg. 1
10:    end if
11: end for
12: font <- SelectUnicodeFont(L_t)
13: doc_out <- Reconstruct(translated, format, font)
14: return doc_out
```

**Algorithm 6** Bounded Safe Postprocessing

```
Input:  decoded model output tokens d, target language L_t, timeout T
Output: postprocessed text, or a controlled TranslationError

Require: pipeline lock is held by the calling request
1: acquire pipeline lock                     // Sec. V-H
2: submit PreprocessTask(x, L_s, L_t) to isolated worker process
3: wait up to T seconds for preprocessing result
4: if timeout then
5:     terminate worker process; join; discard pool
6:     release pipeline lock
7:     raise TranslationError("timed out")
8: end if
9: run IndicTrans2 inference in main process using preprocessed input  // model resident, Sec. V-C
10: submit PostprocessTask(d, L_t) to isolated worker process
11: wait up to T seconds for postprocessing result
12: if timeout then
13:     terminate worker process; join; discard pool
14:     release pipeline lock
15:     raise TranslationError("timed out")
16: end if
17: release pipeline lock
18: return postprocessed text
Ensure: no worker process remains alive beyond a failed call
```

---

## VIII. EXPERIMENTAL SETUP

### A. Hardware Environment

All functional, reliability, and performance evaluation reported in this paper was conducted on a single CPU-only development workstation; no GPU acceleration was used or is required by IndicBridge's inference pipeline as configured. Table III summarizes the verified hardware environment.

**TABLE III**
**EXPERIMENTAL HARDWARE ENVIRONMENT**

| Component | Configuration |
|---|---|
| Compute device | CPU only (no GPU/CUDA used) |
| Operating system | Windows 11 |
| Inference device setting | `device = auto` → resolves to CPU when CUDA is unavailable |
| Deployment mode evaluated | Single-process backend (development server), also packaged for containerized deployment |

### B. Software Environment

Table IV lists the principal software components and frameworks comprising the evaluated system, drawn directly from the project's dependency configuration.

**TABLE IV**
**SOFTWARE AND FRAMEWORK CONFIGURATION**

| Layer | Technology |
|---|---|
| Translation model runtime | PyTorch [18], Hugging Face Transformers [19] |
| Translation pre/postprocessing | IndicTransToolkit, IndicNLP Library [27], Moses tokenizer [28] |
| Speech recognition | Whisper (openai-whisper), "base" model size |
| Speech synthesis | Meta MMS-TTS (facebook/mms-tts-\*) [21] |
| Optical character recognition | EasyOCR (CRAFT-based detection [20]) |
| Document parsing | Format-specific TXT/DOCX/PDF extraction |
| Backend API framework | FastAPI (ASGI, Python) |
| Frontend framework | React 19, TypeScript, Tailwind CSS |
| Persistence / status | MongoDB (optional; system-status reporting with graceful degradation) |
| Containerization | Docker, Docker Compose |

### C. Model Configuration

Table V documents the three IndicTrans2 model directions integrated into IndicBridge, together with the shared inference configuration applied across all directions: a beam width of five, a maximum sequence length of 256 tokens, a translation cache capacity of 512 entries, and a chunking threshold of 300 characters.

**TABLE V**
**TRANSLATION MODEL CONFIGURATION**

| Model Direction | IndicTrans2 Repository | Purpose |
|---|---|---|
| English → Indic | ai4bharat/indictrans2-en-indic-dist-200M | Translating English source text into any of the ten supported Indian languages |
| Indic → English | ai4bharat/indictrans2-indic-en-dist-200M | Translating any of the ten supported Indian languages into English |
| Indic → Indic | ai4bharat/indictrans2-indic-indic-dist-320M | Direct translation between two Indian languages without pivoting through English |

### D. Evaluation Procedure

The evaluation reported in Section IX was conducted in five stages. First, functional translation verification exercised the four representative language pairs listed in Section IX-A against the live backend to confirm correct end-to-end operation of the routing, preprocessing, inference, and postprocessing stages. Second, live multimodal verification exercised the speech-translation and OCR-translation workflows using genuine audio and image inputs rather than mocked service responses, with results confirmed both at the API level and through the deployed React web client, including inspection of browser console output and network request status. Third, a sequential reliability stress test issued 100 translation requests using distinct, non-repeating text for every request, specifically to prevent the translation cache from masking genuine model inference, while continuously sampling the backend process's thread count, child-process count, and resident memory. Fourth, concurrent-request evaluation issued batches of 5 and 10 simultaneous translation requests from independent client threads while polling the system health endpoint throughout, to assess whether concurrent load degraded availability or produced corrupted output. Fifth, regression verification re-executed the backend automated test suite and the frontend type-checking and production build after every architectural change, to confirm that the reliability modifications described in Section V-H did not alter existing functional behavior.

### E. Evaluation Metrics

The metrics reported in Section IX characterize functional correctness and operational reliability rather than translation quality in the sense of automatic adequacy or fluency metrics. Specifically, the evaluation reports: request success rate, defined as the proportion of issued requests that completed with a valid translated response; failure count and timeout count, tracked as distinct outcomes; average and 95th-percentile response latency, as defined in Equations (8) and the accompanying percentile discussion in Section VI-H; thread-count and process-count stability, measured before and after each test as a direct indicator of the resource-leak behavior addressed in Section V-H; resident memory stability; and, for the OCR workflow specifically, the aggregate OCR confidence defined in Equation (9). Classical automatic translation-quality metrics such as BLEU [14], ROUGE [15], chrF [16], or COMET [17] were not computed in this evaluation, since doing so would require a held-out reference-translated corpus for the supported language pairs, which was not constructed as part of this work; these metrics are discussed in Section II and revisited as a direction for future evaluation in Section XIII, but no such score is reported or implied for IndicBridge in this paper.

---

## IX. RESULTS AND DISCUSSION

### A. Translation Output Analysis

Table VI reports representative translation outputs obtained directly from the live backend for four verified language pairs, spanning all three model directions described in Section IV-C: English-to-Indic, Indic-to-English, and Indic-to-Indic.

**TABLE VI**
**REPRESENTATIVE MULTILINGUAL TRANSLATION OUTPUTS**

| Pair | Model Direction | Source Text | Translated Output |
|---|---|---|---|
| English → Hindi | EN_INDIC | "The weather is very nice today" | "आज मौसम बहुत अच्छा है।" |
| Hindi → Tamil | INDIC_INDIC | "धन्यवाद" | "நன்றி." |
| Tamil → English | INDIC_EN | "நன்றி" | "Thank you" |
| Bengali → Telugu | INDIC_INDIC | "আপনি কেমন আছেন?" | "మీరు ఎలా ఉన్నారు?" |

The outputs in Table VI confirm correct operation of all three routed model directions, including the direct Indic-to-Indic pathway exercised by the Hindi-to-Tamil and Bengali-to-Telugu pairs, which does not pivot through English. Each output was obtained through the live API rather than reconstructed from the underlying model documentation, and each was independently re-verified on a freshly restarted backend process following the reliability modifications described in Section V-H, confirming that those modifications did not alter translation correctness for these pairs.

### B. Speech Translation Results

The speech-translation workflow was verified using a genuine audio input rather than a mocked transcription or synthesis service. An English utterance, "Hello, how are you today? I hope you are doing well.", synthesized to a WAV audio file, was submitted to the full speech-translation pipeline of Fig. 4. Whisper transcribed the audio verbatim as "Hello, how are you today? I hope you are doing well.", correctly identifying the spoken language as English. The transcription was translated to "नमस्ते, आज आप कैसे हैं? मुझे आशा है कि आप ठीक हैं।", and MMS-TTS synthesized this translation into a Hindi-language WAV file that was confirmed to be a valid, playable audio artifact, mono, 16-bit, sampled at 16 kHz, of approximately five seconds' duration, verified both through direct waveform-header inspection and through successful playback readiness within the browser's native audio element in the deployed web client. This result was reproduced identically through the React frontend, with the transcription, translation, and synthesized audio each displayed correctly and no errors present in the browser console or in backend logs during the request.

### C. OCR Translation Results

The OCR-translation workflow was verified using a rendered image containing the clearly legible English text "Welcome to India". EasyOCR extracted the text as "Welcome India", omitting the connective word "to", an outcome consistent with ordinary recognition variability at the resolution and rendering used for the test image rather than an integration defect, and reported an aggregate OCR confidence, computed as in Equation (9), of approximately 93.5 percent. The extracted text was translated to "भारत का स्वागत है।", and this result, including the extracted text, the reported confidence value, and the translated output, was confirmed identically through both the live backend API and the deployed React web client, with no errors present in the browser console or backend logs during the request.

### D. Reliability Stress Test

Table VII reports the outcome of the 100-request sequential reliability stress test described in Section VIII-D, conducted with distinct, non-repeating text on every request to guarantee genuine model inference rather than cache-served responses.

**TABLE VII**
**100-REQUEST RELIABILITY STRESS TEST RESULTS**

| Metric | Value |
|---|---|
| Requests issued | 100 |
| Successful requests | 100 |
| Failed requests | 0 |
| Timed-out requests | 0 |
| Initial thread count | 26 |
| Final thread count | 26 |
| Initial process count | 1 |
| Final process count | 1 |
| Initial resident memory | 2789.0 MB |
| Final resident memory | 2786.0 MB |
| Average response latency | 2.537 s |
| 95th-percentile latency | 2.674 s |

Every one of the 100 requests completed successfully, with zero failures and zero timeouts. Critically, the process count associated with the isolated preprocessing/postprocessing worker introduced in Section V-H remained at exactly one throughout the test, confirming that the process-based reliability architecture does not accumulate additional processes under sustained sequential load, and the thread count returned to its initial value of 26 at the conclusion of the test, in direct contrast to the unbounded thread accumulation, reaching 69 threads under repeated fault triggering, that motivated the redesign described in Section V-H. Resident memory remained effectively flat across the test, with the isolated worker process itself, measured separately, consuming approximately 248 MB, confirming that IndicTrans2 model weights, which occupy the majority of the process's memory footprint, are not duplicated into the worker process, consistent with the architectural intent stated in Section V-H.

### E. Concurrent Request Evaluation

Concurrent-request evaluation issued batches of 5 and, subsequently, 10 simultaneous translation requests, each using distinct text, from independent client threads. In both batches, every request completed successfully, and the system health endpoint remained responsive throughout, answering every poll issued during the concurrent burst. Inspection of individual translated outputs confirmed that each response correctly corresponded to its own input, with no cross-request corruption of translated text, an outcome attributable to the pipeline lock described in Section V-H, which serializes each request's use of the shared preprocessing and postprocessing state rather than permitting concurrent requests to interleave against it. The process count associated with the isolated worker remained at one throughout both concurrent batches. The backend's request-handling thread count increased with concurrent load, a behavior attributable to the ASGI framework's own thread pool sizing for offloading synchronous work rather than to the reliability architecture of Section V-H, and this count was observed to plateau and, between successive bursts, partially recede, rather than increasing without bound across repeated bursts.

### F. System Health and Resource Analysis

Throughout evaluation, the system health endpoint consistently reported all three IndicTrans2 model directions as loaded, the translation engine as active, and the backend API as healthy. MongoDB, integrated as an optional infrastructure dependency for system-status reporting rather than as a requirement for translation functionality, was independently verified to connect successfully when available, and the health endpoint was confirmed to report MongoDB's status as a distinct, non-blocking field rather than allowing its unavailability to mark the entire system as unhealthy, consistent with the graceful-degradation requirement in Section III-C. The process-isolation mechanism of Section V-H was confirmed, through direct process inspection during the stress test of Section IX-D, to maintain exactly one auxiliary worker process at all times during normal operation, and was additionally confirmed, through deliberate reproduction of the original queue-imbalance fault in isolation, to terminate a genuinely hung worker process and recover with a fresh worker for the subsequent request, rather than requiring a full backend restart to clear the fault, as the original thread-based mechanism did.

### G. Discussion

The results reported above support several observations regarding the integration and operation of IndicTrans2 within a multimodal service. First, the four representative language pairs in Table VI, together with the live speech and OCR results in Sections IX-B and IX-C, demonstrate that a single translation core, reached through a common preprocessing, routing, and postprocessing pathway, can serve text, speech, and image inputs correctly without modality-specific translation logic, supporting the architectural premise introduced in Section IV. Second, the availability of a dedicated Indic-to-Indic model direction, exercised by the Hindi-to-Tamil and Bengali-to-Telugu pairs, confirms that direct regional-language translation is both supported and functioning correctly within the evaluated system, avoiding the additional inference pass and compounded error that a forced English pivot would introduce. Third, CPU-only inference, while sufficient to complete all functional and reliability testing reported here, including a sustained 100-request sequential run with an average latency near 2.5 seconds per request, is measurably slower than GPU-accelerated inference would be expected to be, and this latency, together with the memory footprint of holding up to three model directions and one auxiliary Whisper and per-language MMS-TTS model concurrently, represents a practical constraint on deployment density discussed further in Section XII. Fourth, and most significantly for the reliability contribution of this work, the stress and concurrency results in Sections IX-D and IX-E demonstrate that the process-isolation and pipeline-locking architecture of Section V-H eliminates, under sustained real-inference load, the thread-accumulation failure mode that was empirically observed, at 69 leaked threads, under the original thread-based design, without requiring the IndicTrans2 models themselves to be duplicated or relocated out of the main process. This result is presented as an operational-reliability finding specific to the integration of a third-party inference library into a concurrently accessed service, rather than as a claim regarding the translation quality or architectural novelty of IndicTrans2 itself.

---

**Fig. 7.** Outcome distribution of the 100-request reliability stress test.

*(Chart data: Successful Requests = 100; Failed Requests = 0; Timeouts = 0, plotted as a three-category bar chart with a shared count axis.)*

---

**Fig. 8.** Resource stability before and after sequential translation stress testing.

*(Chart data, presented as three separate panels rather than a single shared axis, since the underlying units differ: Panel (a) Thread count — Initial = 26, Final = 26. Panel (b) Process count — Initial = 1, Final = 1. Panel (c) Resident memory in megabytes — Initial = 2789.0 MB, Final = 2786.0 MB.)*

Figures 7 and 8 present the stress-test outcomes of Table VII in graphical form. Figure 7 shows the complete absence of failed or timed-out requests across all 100 issued requests, all of which succeeded. Figure 8 presents thread count, process count, and resident memory as three separate panels rather than a single combined axis, since combining counts of threads and processes with a memory quantity measured in megabytes onto one axis would visually distort the relative scale of each measurement; each panel independently shows an initial and a final measurement that are effectively unchanged, directly supporting the absence-of-leak conclusion drawn in Section IX-D.

---

## X. COMPARATIVE ANALYSIS

Table VIII situates IndicBridge functionally alongside Google Translate, the broader IndicTrans2 model ecosystem released independently of this work, NLLB-based translation approaches, and MarianMT-based approaches. The comparison is restricted to functional and architectural coverage rather than translation accuracy, since no comparative accuracy evaluation across these systems was conducted as part of this work, and none of the accuracy figures publicly reported for these systems were obtained under a common, reproducible evaluation protocol that would support a fair ranking.

**TABLE VIII**
**FUNCTIONAL COMPARISON OF MULTILINGUAL TRANSLATION FRAMEWORKS**

| System | Indian Language Focus | Direct Indic-to-Indic | Speech Workflow | OCR Workflow | Document Workflow | Self-Hosted API | Runtime Analytics | Operational Stress Evaluation |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Google Translate | Partial (among many languages) | Not publicly documented | Yes (product feature) | Yes (product feature) | Limited | No (hosted, proprietary) | Not applicable to external users | Not publicly documented |
| IndicTrans2 model ecosystem [7] | Yes (22 scheduled languages) | Yes (dedicated model) | No (model only) | No (model only) | No (model only) | Self-hostable (model weights only) | No | Not documented as part of model release |
| NLLB-based approaches [12] | Partial (covered among 200+ languages) | Yes (single multilingual model) | No (model only) | No (model only) | No (model only) | Self-hostable (model weights only) | No | Not documented as part of model release |
| MarianMT-based approaches [13] | Partial (depends on trained pair) | Depends on available pair models | No (toolkit only) | No (toolkit only) | No (toolkit only) | Self-hostable (toolkit) | No | Not documented as part of toolkit |
| **IndicBridge (this work)** | Yes (10 Indian languages + English) | Yes (dedicated model, routed) | Yes (Whisper + MMS-TTS) | Yes (EasyOCR) | Yes (TXT/DOCX/PDF) | Yes (FastAPI, containerized) | Yes (dedicated analytics module) | Yes (Sec. IX-D, IX-E) |

Table VIII indicates that the models underlying IndicTrans2, NLLB, and MarianMT are, in their released form, text-to-text translation components rather than complete multimodal services, a characterization consistent with the research-gap discussion in Section II-K. Google Translate, as a hosted product, does expose speech and OCR functionality to end users, but its internal architecture, self-hosting option, and operational reliability characteristics are not publicly documented and are therefore marked accordingly rather than assumed. IndicBridge's distinguishing position in Table VIII is architectural rather than accuracy-based: it is the only entry in the table that combines a directly routed Indic-to-Indic translation model with speech, OCR, and document workflows behind a single self-hosted API, together with runtime analytics and a documented operational stress evaluation of the kind reported in Section IX. This comparison should not be read as evidence that IndicBridge produces higher-quality translations than any listed system, a question this work does not evaluate.

---

## XI. APPLICATIONS

The multimodal architecture described in Sections IV and V is applicable to several practical settings in which Indian-language communication currently depends on manual translation or is simply unavailable. In education, the document- and text-translation workflows can support translation of instructional material between English and regional languages, and the speech-translation workflow can assist learners in converting spoken explanations across languages. In government and e-governance contexts, where official communication and public information are frequently published in English or in a single dominant regional language, the document-translation pipeline offers a mechanism for producing regional-language versions of forms, notices, and informational material without manual re-typing, while OCR-based translation extends this capability to scanned or photographed physical documents that are not available in machine-readable text form. In tourism and public information accessibility, the speech- and OCR-translation workflows are directly applicable to translating spoken queries and photographed signage, menus, or notices encountered by a traveler unfamiliar with the local language. For multilingual document processing more broadly, the ability to translate TXT, DOCX, and PDF files while preserving paragraph structure supports organizations that must maintain parallel-language versions of reports, manuals, or correspondence. Finally, the direct Indic-to-Indic translation pathway is of particular relevance to cross-regional communication within India itself, where two speakers of different regional languages, neither of whom may be fully comfortable in English, can be supported without a forced and error-compounding pivot through a third language.

---

## XII. LIMITATIONS

Several limitations of the evaluated system are acknowledged directly. Inference latency, measured at an average of approximately 2.5 seconds per request in Section IX-D, reflects CPU-only execution and would be expected to improve substantially under GPU acceleration, which was not evaluated in this work. The memory footprint associated with holding up to three IndicTrans2 model directions, a Whisper model, and multiple per-language MMS-TTS models resident in memory simultaneously is non-trivial, and constrains the deployment density achievable on a single host without careful model-loading strategy. The pipeline lock introduced in Section V-H, while eliminating the specific correctness and reliability defects described there, serializes translation inference across concurrent requests by design, so that concurrent throughput under sustained load is bounded by single-request latency rather than by available parallel compute; this is a deliberate reliability-correctness trade-off rather than an oversight, but it is a genuine constraint on throughput under heavy simultaneous demand. EasyOCR's supported-language subset within IndicBridge, covering seven of the eleven languages supported by the translation core, is narrower than the full translation language scope, limiting OCR-based translation for the remaining four languages until recognition models for those scripts are integrated. Whisper's transcription quality, as with any automatic speech recognition system, varies with audio quality, speaker accent, and background noise, none of which were systematically varied in the evaluation reported here, which used a single synthesized utterance under clean audio conditions. Translation quality itself was not evaluated using automatic metrics such as BLEU, chrF, or COMET, nor through human evaluation, in this work, and the confidence and alternative-translation features described in Section V-F report a beam-search-derived confidence score rather than an independently validated correctness estimate. Finally, the evaluated deployment is a local, single-host configuration; distributed or cloud-native deployment characteristics, including behavior under load substantially exceeding the concurrency levels evaluated in Section IX-E, were not assessed.

---

## XIII. FUTURE WORK

Several directions for extending this work follow directly from the limitations identified in Section XII. GPU-accelerated inference is a natural next step for reducing per-request latency, and could be complemented by model quantization or export to an inference-optimized runtime such as ONNX Runtime to reduce both latency and memory footprint without requiring GPU hardware. Model distillation, applied to the already-distilled IndicTrans2 checkpoints integrated in this work, may further reduce inference cost for resource-constrained deployment. Extending OCR-supported language coverage to the four languages currently unsupported by EasyOCR within the pipeline, and broadening dialect coverage beyond the standard registers currently modeled by IndicTrans2, would extend the practical reach of the system. A streaming variant of the speech-translation pipeline, incrementally transcribing and translating audio rather than requiring a complete utterance before processing begins, would reduce perceived latency for conversational use. A mobile or offline-capable client, potentially relying on quantized or distilled models running on-device, would extend applicability to settings with limited or intermittent connectivity. Rigorous translation-quality evaluation using automatic metrics such as BLEU [14], chrF [16], and COMET [17] against held-out reference-translated corpora for the supported language pairs, together with structured human evaluation, is identified as a priority extension not undertaken in this work, since the evaluation reported in Section IX is intentionally scoped to functional correctness and operational reliability rather than translation adequacy. Finally, cloud-native, horizontally distributed deployment of the reliability architecture described in Section V-H, including distributed variants of the process-isolation and caching mechanisms across multiple backend instances, would extend the concurrency evaluation of Section IX-E to substantially larger simultaneous request volumes than were exercised in this work.

---

## XIV. CONCLUSION

This paper presented IndicBridge, a multimodal translation framework that integrates the pretrained IndicTrans2 model family into a unified service supporting text, speech, document, and image translation for English and ten Indian regional languages. Rather than proposing a new translation model or training procedure, this work addressed the engineering problem of operating an existing, high-quality multilingual neural machine translation system reliably and consistently across heterogeneous input modalities, through a layered architecture in which a single translation core, comprising language detection, script-aware preprocessing, direction-based model routing among English-to-Indic, Indic-to-English, and Indic-to-Indic pretrained models, and postprocessing, is shared by dedicated speech, OCR, and document workflows built respectively on Whisper, MMS-TTS, and EasyOCR. A central contribution of this work is the identification and resolution of a genuine reliability defect in the inference pipeline, arising from an internal, unbounded queuing mechanism within a third-party postprocessing library combined with an imbalanced calling pattern in an auxiliary code path, which was found to accumulate up to 69 leaked threads under repeated triggering and to degrade the availability of otherwise unrelated requests. The resulting process-isolated, lock-serialized reliability architecture was validated through a controlled 100-request sequential stress test using non-cached, genuinely re-computed translations, achieving 100 successful requests with zero failures and zero timeouts while maintaining a constant worker-process count and a stable thread count, and was further validated under concurrent load of 5 and 10 simultaneous requests without loss of output integrity or service availability. Representative translation outputs across all three model directions, together with live, non-mocked verification of the speech- and OCR-translation workflows, confirmed correct end-to-end functional behavior of the integrated system. Collectively, these results support the conclusion that the principal contribution of IndicBridge lies not in the translation model itself, which is adopted from AI4Bharat's IndicTrans2 release without modification, but in the systematic multimodal integration and reliability engineering required to operate it as a dependable, extensible translation service.

---

## REFERENCES

[1] P. F. Brown, S. A. Della Pietra, V. J. Della Pietra, and R. L. Mercer, "The mathematics of statistical machine translation: Parameter estimation," *Computational Linguistics*, vol. 19, no. 2, pp. 263–311, 1993.

[2] I. Sutskever, O. Vinyals, and Q. V. Le, "Sequence to sequence learning with neural networks," in *Advances in Neural Information Processing Systems (NeurIPS)*, 2014, pp. 3104–3112.

[3] D. Bahdanau, K. Cho, and Y. Bengio, "Neural machine translation by jointly learning to align and translate," in *Proc. International Conference on Learning Representations (ICLR)*, 2015.

[4] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, and I. Polosukhin, "Attention is all you need," in *Advances in Neural Information Processing Systems (NeurIPS)*, 2017, pp. 5998–6008.

[5] M. Johnson, M. Schuster, Q. V. Le, M. Krikun, Y. Wu, Z. Chen, N. Thorat, F. Viégas, M. Wattenberg, G. Corrado, M. Hughes, and J. Dean, "Google's multilingual neural machine translation system: Enabling zero-shot translation," *Transactions of the Association for Computational Linguistics (TACL)*, vol. 5, pp. 339–351, 2017.

[6] G. Ramesh, S. Doddapaneni, A. Bheemaraj, M. Jobanputra, R. AK, A. Sharma, S. Sahoo, H. Diddee, D. J, K. Kakwani, N. Kumar, A. Pradeep, S. Nagaraj, K. Deepak, V. Raghavan, A. Kunchukuttan, P. Kumar, and M. M. Khapra, "Samanantar: The largest parallel corpus collection for Indic languages," *Transactions of the Association for Computational Linguistics (TACL)*, vol. 10, pp. 145–162, 2022.

[7] J. Gala, P. A. Chitale, R. AK, S. Doddapaneni, V. Gumma, A. Kumar, J. Nawale, A. Sujatha, R. Puduppully, V. Raghavan, P. Kumar, M. M. Khapra, R. Dabre, and A. Kunchukuttan, "IndicTrans2: Towards high-quality and accessible machine translation models for all 22 scheduled Indian languages," *Transactions on Machine Learning Research (TMLR)*, 2023.

[8] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, "Robust speech recognition via large-scale weak supervision," in *Proc. International Conference on Machine Learning (ICML)*, 2023, pp. 28492–28518.

[9] R. Sennrich, B. Haddow, and A. Birch, "Neural machine translation of rare words with subword units," in *Proc. 54th Annual Meeting of the Association for Computational Linguistics (ACL)*, 2016, pp. 1715–1725.

[10] T. Kudo and J. Richardson, "SentencePiece: A simple and language independent subword tokenizer and detokenizer for neural text processing," in *Proc. Conference on Empirical Methods in Natural Language Processing (EMNLP): System Demonstrations*, 2018, pp. 66–71.

[11] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of deep bidirectional transformers for language understanding," in *Proc. Conference of the North American Chapter of the Association for Computational Linguistics (NAACL)*, 2019, pp. 4171–4186.

[12] NLLB Team, M. R. Costa-jussà, J. Cross, O. Çelebi, M. Elbayad, K. Heafield, K. Heffernan, E. Kalbassi, J. Lam, D. Licht, J. Maillard, A. Sun, S. Wang, G. Wenzek, A. Youngblood, B. Akula, L. Barrault, G. M. Gonzalez, P. Hansanti, J. Hoffman, S. Jarrett, K. R. Sadagopan, D. Rowe, S. Spruit, C. Tran, P. Andrews, N. F. Ayan, S. Bhosale, S. Edunov, A. Fan, C. Gao, V. Goswami, F. Guzmán, P. Koehn, A. Mourachko, C. Ropers, S. Saleem, H. Schwenk, and J. Wang, "No language left behind: Scaling human-centered machine translation," *arXiv preprint arXiv:2207.04672*, 2022.

[13] M. Junczys-Dowmunt, R. Grundkiewicz, T. Dwojak, H. Hoang, K. Heafield, T. Neckermann, F. Seide, U. Germann, A. Fikri Aji, N. Bogoychev, A. F. T. Martins, and A. Birch, "Marian: Fast neural machine translation in C++," in *Proc. 56th Annual Meeting of the Association for Computational Linguistics (ACL): System Demonstrations*, 2018, pp. 116–121.

[14] K. Papineni, S. Roukos, T. Ward, and W.-J. Zhu, "BLEU: A method for automatic evaluation of machine translation," in *Proc. 40th Annual Meeting of the Association for Computational Linguistics (ACL)*, 2002, pp. 311–318.

[15] C.-Y. Lin, "ROUGE: A package for automatic evaluation of summaries," in *Text Summarization Branches Out: Proc. ACL Workshop*, 2004, pp. 74–81.

[16] M. Popović, "chrF: Character n-gram F-score for automatic MT evaluation," in *Proc. Tenth Workshop on Statistical Machine Translation (WMT)*, 2015, pp. 392–395.

[17] R. Rei, C. Stewart, A. C. Farinha, and A. Lavie, "COMET: A neural framework for MT evaluation," in *Proc. Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 2020, pp. 2685–2702.

[18] A. Paszke, S. Gross, F. Massa, A. Lerer, J. Bradbury, G. Chanan, T. Killeen, Z. Lin, N. Gimelshein, L. Antiga, A. Desmaison, A. Köpf, E. Yang, Z. DeVito, M. Raison, A. Tejani, S. Chilamkurthy, B. Steiner, L. Fang, J. Bai, and S. Chintala, "PyTorch: An imperative style, high-performance deep learning library," in *Advances in Neural Information Processing Systems (NeurIPS)*, 2019, pp. 8026–8037.

[19] T. Wolf, L. Debut, V. Sanh, J. Chaumond, C. Delangue, A. Moi, P. Cistac, T. Rault, R. Louf, M. Funtowicz, J. Davison, S. Shleifer, P. von Platen, C. Ma, Y. Jernite, J. Plu, C. Xu, T. Le Scao, S. Gugger, M. Drame, Q. Lhoest, and A. M. Rush, "Transformers: State-of-the-art natural language processing," in *Proc. Conference on Empirical Methods in Natural Language Processing (EMNLP): System Demonstrations*, 2020, pp. 38–45.

[20] Y. Baek, B. Lee, D. Han, S. Yun, and H. Lee, "Character region awareness for text detection," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, 2019, pp. 9365–9374.

[21] V. Pratap, A. Tjandra, B. Shi, P. Tomasello, A. Babu, S. Kundu, A. Elkahky, Z. Ni, A. Vyas, M. Fazel-Zarandi, A. Baevski, Y. Adi, X. Zhang, W.-N. Hsu, A. Conneau, and M. Auli, "Scaling speech technology to 1,000+ languages," *arXiv preprint arXiv:2305.13516*, 2023.

[22] M. T. Nygard, *Release It!: Design and Deploy Production-Ready Software*, 2nd ed. Raleigh, NC, USA: Pragmatic Bookshelf, 2018.

[23] J. Gehring, M. Auli, D. Grangier, D. Yarats, and Y. N. Dauphin, "Convolutional sequence to sequence learning," in *Proc. International Conference on Machine Learning (ICML)*, 2017, pp. 1243–1252.

[24] G. Klein, Y. Kim, Y. Deng, J. Senellart, and A. M. Rush, "OpenNMT: Open-source toolkit for neural machine translation," in *Proc. 55th Annual Meeting of the Association for Computational Linguistics (ACL): System Demonstrations*, 2017, pp. 67–72.

[25] A. Fan, S. Bhosale, H. Schwenk, Z. Ma, A. El-Kishky, S. Goyal, M. Baines, O. Celebi, G. Wenzek, V. Chaudhary, N. Goyal, T. Birch, V. Liptchinsky, S. Edunov, E. Grave, M. Auli, and A. Joulin, "Beyond English-centric multilingual machine translation," *Journal of Machine Learning Research (JMLR)*, vol. 22, no. 107, pp. 1–48, 2021.

[26] M. Artetxe and H. Schwenk, "Massively multilingual sentence embeddings for zero-shot cross-lingual transfer and beyond," *Transactions of the Association for Computational Linguistics (TACL)*, vol. 7, pp. 597–610, 2019.

[27] A. Kunchukuttan, "The IndicNLP library," 2020. [Online]. Available: https://github.com/anoopkunchukuttan/indic_nlp_library

[28] P. Koehn, H. Hoang, A. Birch, C. Callison-Burch, M. Federico, N. Bertoldi, B. Cowan, W. Shen, C. Moran, R. Zens, C. Dyer, O. Bojar, A. Constantin, and E. Herbst, "Moses: Open source toolkit for statistical machine translation," in *Proc. 45th Annual Meeting of the Association for Computational Linguistics (ACL): Demo and Poster Sessions*, 2007, pp. 177–180.

---

**END OF IEEE PAPER — PART 2**

---

### Paper Validation Report (not part of the paper)

- Combined approximate word count (Part 1 + Part 2, prose only, excluding tables/references): ~7,800–8,400 words
- Total sections: 14 (I–XIV) plus Abstract, Keywords, and References
- Total figures: 8 (Fig. 1–8)
- Total tables: 8 (Table I–VIII)
- Total equations: 9 (Eq. 1–9)
- Total algorithms: 6 (Algorithm 1–6)
- Total references: 28
- Values intentionally marked "Not recorded" / "Not publicly documented" / "Not documented": Google Translate's internal Indic-to-Indic routing, self-hosting architecture, and stress-test documentation in Table VIII (marked "Not publicly documented" since these are not disclosed by the provider); IndicTrans2/NLLB/MarianMT release-level operational stress documentation in Table VIII (marked "Not documented as part of model/toolkit release" since these are model/toolkit releases, not deployed services)
- Claims explicitly omitted because evidence was unavailable: BLEU/ROUGE/chrF/COMET scores for IndicBridge output (not computed — no reference corpus was built); GPU inference performance (not evaluated — CPU-only environment); human evaluation results (not conducted); any claim that IndicBridge produces more accurate translations than Google Translate, NLLB, or MarianMT (no comparative accuracy evaluation was performed)
