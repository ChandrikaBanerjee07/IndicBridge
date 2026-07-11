"""Worker-process entry points for IndicTransToolkit's ``IndicProcessor``.

Runs in a dedicated subprocess (see ``process_isolation.py``) instead of the
main FastAPI process/threads.

Why a subprocess and not just "be careful in-process": ``IndicProcessor``
passes state from ``preprocess_batch()`` to ``postprocess_batch()`` through
an internal ``queue.Queue`` whose ``.get()`` call has no timeout. If that
queue is ever short an item — which our own code was doing, see
``inference.py`` — the call blocks forever. A thread stuck in that state can
never be reclaimed (Python cannot force-kill a thread); a *process* can be
terminated by the OS regardless of what it's doing internally. Isolating
these calls here means a worst-case hang costs one killable subprocess, not
a permanently leaked thread.

Every function here must be a plain top-level, module-level, picklable
callable: Windows' `multiprocessing` `spawn` start method pickles the target
by module + qualified name and re-imports this module fresh in the child
process. This module deliberately imports nothing from `app.main` or
anything that starts a web server, so re-importing it in a spawned child
cannot recursively boot another FastAPI/Uvicorn instance.
"""

from IndicTransToolkit import IndicProcessor

_processor: IndicProcessor | None = None


def _get_processor() -> IndicProcessor:
    global _processor
    if _processor is None:
        _processor = IndicProcessor(inference=True)
    return _processor


def init_worker() -> None:
    """Process-pool initializer: build this worker's IndicProcessor once, at
    process startup, instead of on the first call."""
    _get_processor()


def run_preprocess_batch(texts: list[str], src_lang: str, tgt_lang: str) -> list[str]:
    return _get_processor().preprocess_batch(texts, src_lang=src_lang, tgt_lang=tgt_lang)


def run_postprocess_batch(sents: list[str], lang: str) -> list[str]:
    return _get_processor().postprocess_batch(sents, lang=lang)
