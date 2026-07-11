"""End-to-end IndicTrans2 inference pipeline.

    input -> preprocessing -> tokenization -> IndicTrans2 model -> decoder
    -> detokenization -> postprocessing -> translated output

Language detection is a separate, opt-in step (see detector.py) — callers of
this pipeline already know both source and target languages.

Root cause of the "postprocessing hang" (read before touching this file):
IndicTransToolkit's `IndicProcessor` passes per-call state from
`preprocess_batch()` to `postprocess_batch()` through an internal
`queue.Queue`. Every sentence preprocessed puts one placeholder map on that
queue; `postprocess_batch()` calls the queue's `.get()` — which blocks
*forever*, no timeout — once per sentence it's asked to postprocess. This
project's own `run_inference_with_alternatives` used to preprocess once but
then call postprocess once per alternative beam width (2+ times) — an
`N puts, N+1 gets` mismatch that deterministically blocked forever on the
second alternative, every single time `num_alternatives >= 3` was requested
(i.e. every real use of the confidence/alternatives panel). That single
leaked, permanently-blocked worker thread (Python cannot force-kill a
thread) then sat forever waiting on the shared queue; when an unrelated
later request's preprocessing put a fresh item on that same queue, the old
dead thread could win the wakeup race and steal it, starving the *new*
request's own postprocess call and leaking another thread — a self-feeding
chain that, given enough triggering requests, degrades into the CPU
contention/thread pileup this fix addresses. It was misdiagnosed as "certain
text patterns" because the trigger is really about call *timing/ordering*
across concurrent requests, not text content.

Two changes fix this for good:
1. `run_inference_with_alternatives` now does a fresh preprocess call for
   every alternative it postprocesses, keeping puts and gets 1:1 for every
   call — the mismatch that caused the guaranteed hang is gone.
2. `_pipeline_lock` serializes the *entire* preprocess -> generate ->
   postprocess sequence for one logical translation. IndicProcessor's queue
   is a single instance shared across every direction/request; even with
   balanced put/get counts, two overlapping requests could still have
   request B's postprocess call drain request A's placeholder map (FIFO
   order, not per-caller). Holding the lock for the full sequence makes that
   impossible by construction — one translation's use of the shared
   processor completes before the next one starts.
3. As defense-in-depth against any *other*, unknown hang in the third-party
   library (regex backtracking, a transliteration loop, etc.), the actual
   preprocess/postprocess calls run in an isolated worker **process** (see
   `process_isolation.py`), not a thread — so even a genuine, content-driven
   hang can be recovered from by terminating that one process, instead of
   permanently leaking a thread that can never be killed.

Model generation (tokenize -> `model.generate()` -> decode) stays a direct,
unwrapped call in this process: transformers' `generate()` is bounded by
`max_length` (it cannot loop forever), no hang has ever been observed here,
and moving the model into a subprocess would mean either reloading multiple
gigabytes of weights in a second process or shipping tensors across a
process boundary for every request — a real cost for a problem that doesn't
exist at this step.
"""

import logging
import math
from threading import Lock

import torch

from app.domain.entities.language import LanguageCode, get_language
from app.translation.config import ModelDirection, get_translation_settings
from app.translation.exceptions import TranslationError
from app.translation.loader import get_model_loader
from app.translation.process_isolation import isolated_postprocess_batch, isolated_preprocess_batch

logger = logging.getLogger(__name__)

_BASE_TIMEOUT_SECONDS = 25
_MAX_TIMEOUT_SECONDS = 150
_ALTERNATIVE_TIMEOUT_SECONDS = 15

# Serializes every call into IndicProcessor (the shared, stateful third-party
# preprocess/postprocess singleton) across the whole process. See module
# docstring point 2 for why this must wrap the full preprocess->generate->
# postprocess sequence, not just the isolated calls individually.
_pipeline_lock = Lock()


def _flores_code(language_code: str) -> str:
    return get_language(LanguageCode(language_code)).flores_code


def _batch_timeout_seconds(batch_size: int) -> float:
    """Generous, batch-size-scaled timeout: base budget for one item plus a
    couple of seconds per additional item, capped so a pathological batch
    size can't block a worker process indefinitely."""
    return min(_MAX_TIMEOUT_SECONDS, _BASE_TIMEOUT_SECONDS + 2 * batch_size)


def run_inference(text: str, source_lang: str, target_lang: str, direction: ModelDirection) -> str:
    return run_batch_inference([text], source_lang, target_lang, direction)[0]


def run_batch_inference(
    texts: list[str],
    source_lang: str,
    target_lang: str,
    direction: ModelDirection,
) -> list[str]:
    settings = get_translation_settings()
    loader = get_model_loader()

    # Not wrapped in the try/except below: a failure to load the model is a
    # distinct, retriable-elsewhere condition (ModelLoadError) and should
    # propagate as-is rather than being folded into a generic TranslationError.
    loaded = loader.get(direction)

    src_flores = _flores_code(source_lang)
    tgt_flores = _flores_code(target_lang)
    timeout = _batch_timeout_seconds(len(texts))

    with _pipeline_lock:
        preprocessed = isolated_preprocess_batch(texts, src_flores, tgt_flores, timeout)

        try:
            encoded = loaded.tokenizer(
                preprocessed,
                padding="longest",
                truncation=True,
                max_length=settings.max_sequence_length,
                return_tensors="pt",
            ).to(loaded.device)

            with torch.inference_mode():
                generated_tokens = loaded.model.generate(
                    **encoded,
                    num_beams=settings.num_beams,
                    max_length=settings.max_sequence_length,
                    num_return_sequences=1,
                )

            decoded = loaded.tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)
        except Exception as exc:
            logger.exception("Model generation failed")
            raise TranslationError("Model generation failed.") from exc

        return isolated_postprocess_batch(decoded, tgt_flores, timeout)


def run_inference_with_alternatives(
    text: str,
    source_lang: str,
    target_lang: str,
    direction: ModelDirection,
    num_alternatives: int = 3,
) -> tuple[list[str], float]:
    """Returns (translations_best_first, confidence) for one text.

    Confidence is the primary translation's length-normalized beam-search
    log-probability (transformers' `sequences_scores`), exponentiated into
    (0, 1] — a real signal from the model's own decoding, not a fabricated
    number. See app/translation/analysis.py for how this is used and labeled.

    Alternatives are generated as independent single-best `generate()` calls
    at progressively smaller beam widths rather than one call with
    `num_return_sequences>1` (which was tried first and hit the same
    postprocess hang described in this module's docstring). Each alternative
    re-runs preprocessing rather than reusing the primary's preprocessed
    tensor — see the module docstring: this keeps every preprocess call
    matched 1:1 with its own postprocess call, which is what actually fixes
    the hang (a prior version reused one preprocess for all alternatives
    while still postprocessing each one, an unbalanced call pattern that
    blocked forever on the second alternative every time). The extra
    preprocessing is a single short sentence re-tokenized a couple of times —
    negligible cost next to correctness.
    """
    settings = get_translation_settings()
    loader = get_model_loader()
    loaded = loader.get(direction)
    src_flores = _flores_code(source_lang)
    tgt_flores = _flores_code(target_lang)
    primary_timeout = _batch_timeout_seconds(1)

    def _preprocess_and_encode(timeout: float):
        preprocessed = isolated_preprocess_batch([text], src_flores, tgt_flores, timeout)
        return loaded.tokenizer(
            preprocessed,
            padding="longest",
            truncation=True,
            max_length=settings.max_sequence_length,
            return_tensors="pt",
        ).to(loaded.device)

    def _generate_primary(encoded) -> tuple[str, float]:
        with torch.inference_mode():
            primary_output = loaded.model.generate(
                **encoded,
                num_beams=settings.num_beams,
                max_length=settings.max_sequence_length,
                num_return_sequences=1,
                output_scores=True,
                return_dict_in_generate=True,
            )
        primary_decoded = loaded.tokenizer.batch_decode(primary_output.sequences, skip_special_tokens=True)
        primary_text = isolated_postprocess_batch(primary_decoded, tgt_flores, primary_timeout)[0]
        primary_confidence = min(max(math.exp(primary_output.sequences_scores[0].item()), 0.0), 1.0)
        return primary_text, primary_confidence

    def _generate_single_best(num_beams: int, encoded) -> str:
        with torch.inference_mode():
            output = loaded.model.generate(
                **encoded,
                num_beams=num_beams,
                max_length=settings.max_sequence_length,
                num_return_sequences=1,
            )
        decoded = loaded.tokenizer.batch_decode(output, skip_special_tokens=True)
        return isolated_postprocess_batch(decoded, tgt_flores, _ALTERNATIVE_TIMEOUT_SECONDS)[0]

    with _pipeline_lock:
        try:
            encoded = _preprocess_and_encode(primary_timeout)
            primary_text, confidence = _generate_primary(encoded)
        except TranslationError:
            raise
        except Exception as exc:
            logger.exception("Primary translation failed")
            raise TranslationError("Primary translation failed.") from exc

        translations = [primary_text]

        beam_widths = [max(settings.num_beams - step, 1) for step in range(1, num_alternatives)]
        for beam_width in beam_widths:
            try:
                encoded_alt = _preprocess_and_encode(_ALTERNATIVE_TIMEOUT_SECONDS)
                alt_text = _generate_single_best(beam_width, encoded_alt)
            except TranslationError:
                logger.warning(
                    "Alternative translation timed out — skipping this candidate",
                    extra={"beam_width": beam_width, "timeout_seconds": _ALTERNATIVE_TIMEOUT_SECONDS},
                )
                continue
            except Exception:
                logger.exception("Alternative translation failed — skipping this candidate")
                continue

            if alt_text not in translations:
                translations.append(alt_text)

    return translations, confidence
