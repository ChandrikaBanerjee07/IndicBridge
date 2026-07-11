"""Process-isolated execution of IndicTransToolkit's preprocess/postprocess.

Replaces an earlier `ThreadPoolExecutor`-based timeout wrapper. That
approach could bound how long a caller *waited*, but a thread that hangs
past its timeout keeps running forever — Python has no API to force-kill a
thread — so every timeout permanently leaked one live thread. Under
sustained testing this leaked enough threads to starve the CPU and make
otherwise-instant translations time out too (see the root-cause writeup in
`inference.py`).

A single persistent worker *process* (not a thread) runs
`preprocess_batch`/`postprocess_batch` instead. On timeout we can do what a
thread can't: `terminate()` the OS process outright, `join()` it to confirm
it's gone, and start a fresh one for the next request. The IndicTrans2
models themselves stay in the main process — this pool only ever runs the
lightweight, model-free text-processing step (see
`text_processor_worker.py`), so no model weights are duplicated into the
subprocess.

Uses the `spawn` start method explicitly (required on Windows; requested
here on every platform so behavior doesn't silently differ between dev on
Windows and deployment on Linux). `spawn` re-imports the target module in
the child, so the worker module must not import anything that starts a
server — see `text_processor_worker.py`'s docstring.
"""

import logging
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from threading import Lock

from app.translation.exceptions import TranslationError
from app.translation.text_processor_worker import init_worker, run_postprocess_batch, run_preprocess_batch

logger = logging.getLogger(__name__)

_TIMEOUT_MESSAGE = (
    "Translation timed out during text processing. This can happen with a rare "
    "hang in a third-party post-processing library — please try again."
)
_FAILURE_MESSAGE = "Translation failed during text processing."

_mp_context = multiprocessing.get_context("spawn")

_executor: ProcessPoolExecutor | None = None
_executor_lock = Lock()


def _get_executor() -> ProcessPoolExecutor:
    global _executor
    if _executor is None:
        with _executor_lock:
            if _executor is None:
                _executor = ProcessPoolExecutor(max_workers=1, mp_context=_mp_context, initializer=init_worker)
    return _executor


def _discard_and_kill(executor: ProcessPoolExecutor) -> None:
    """Guaranteed cleanup for a broken/hung pool: terminate every worker,
    join to confirm exit, kill anything still alive, then shut down the
    executor's own bookkeeping. Never leaves a zombie or orphaned worker."""
    try:
        processes = list(getattr(executor, "_processes", {}).values())
        for process in processes:
            if process.is_alive():
                process.terminate()
        for process in processes:
            process.join(timeout=5)
            if process.is_alive():
                process.kill()
                process.join(timeout=5)
    finally:
        executor.shutdown(wait=False, cancel_futures=True)


def _recover() -> None:
    global _executor
    with _executor_lock:
        broken, _executor = _executor, None
    if broken is not None:
        _discard_and_kill(broken)


def _run(fn, timeout_seconds: float, *args):
    executor = _get_executor()
    future = executor.submit(fn, *args)
    try:
        return future.result(timeout=timeout_seconds)
    except FutureTimeoutError as exc:
        logger.warning(
            "Text-processing subprocess exceeded its timeout — terminating and replacing the worker",
            extra={"timeout_seconds": timeout_seconds},
        )
        _recover()
        raise TranslationError(_TIMEOUT_MESSAGE) from exc
    except Exception as exc:
        # Covers BrokenProcessPool (worker crashed/killed mid-task) and any
        # other failure inside the worker. Deliberately not `str(exc)` here:
        # a worker-side exception's message/traceback could leak internal
        # file paths — return a fixed, safe message instead.
        logger.exception("Text-processing subprocess failed")
        _recover()
        raise TranslationError(_FAILURE_MESSAGE) from exc


def isolated_preprocess_batch(texts: list[str], src_lang: str, tgt_lang: str, timeout_seconds: float) -> list[str]:
    return _run(run_preprocess_batch, timeout_seconds, texts, src_lang, tgt_lang)


def isolated_postprocess_batch(sents: list[str], lang: str, timeout_seconds: float) -> list[str]:
    return _run(run_postprocess_batch, timeout_seconds, sents, lang)


def shutdown_process_pool() -> None:
    """Call from the app's shutdown lifecycle so no worker process outlives
    the server process."""
    global _executor
    with _executor_lock:
        executor, _executor = _executor, None
    if executor is not None:
        executor.shutdown(wait=True, cancel_futures=True)
