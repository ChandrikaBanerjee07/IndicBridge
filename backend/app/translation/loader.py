"""Singleton, lazily-loaded IndicTrans2 model + tokenizer, one per translation direction.

Each of the three IndicTrans2 directions (en->indic, indic->en, indic->indic)
is only downloaded and loaded into memory the first time it's actually
needed, and then kept resident for the lifetime of the process. Device
placement (CPU/GPU) is resolved once from TranslationSettings.
"""

import logging
import threading
import time

from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, PreTrainedModel, PreTrainedTokenizerBase

from app.translation.config import (
    MODEL_REPOSITORIES,
    ModelDirection,
    get_model_cache_dir,
    get_translation_settings,
)
from app.translation.exceptions import ModelLoadError

logger = logging.getLogger(__name__)


class LoadedModel:
    __slots__ = ("tokenizer", "model", "device")

    def __init__(self, tokenizer: PreTrainedTokenizerBase, model: PreTrainedModel, device: str):
        self.tokenizer = tokenizer
        self.model = model
        self.device = device


class ModelLoader:
    """Thread-safe singleton that lazily loads one model per translation direction."""

    _instance: "ModelLoader | None" = None
    _instance_lock = threading.Lock()

    def __new__(cls) -> "ModelLoader":
        with cls._instance_lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._models = {}
                instance._load_locks = {direction: threading.Lock() for direction in ModelDirection}
                cls._instance = instance
            return cls._instance

    def get(self, direction: ModelDirection) -> LoadedModel:
        if direction in self._models:
            return self._models[direction]

        with self._load_locks[direction]:
            if direction in self._models:  # re-check: another thread may have loaded it while we waited
                return self._models[direction]

            settings = get_translation_settings()
            repo_id = MODEL_REPOSITORIES[direction]
            device = settings.resolved_device
            cache_dir = get_model_cache_dir(direction)

            logger.info(
                "Loading IndicTrans2 model",
                extra={"repo_id": repo_id, "direction": direction.value, "device": device, "cache_dir": str(cache_dir)},
            )
            started_at = time.perf_counter()
            try:
                tokenizer = AutoTokenizer.from_pretrained(
                    repo_id,
                    trust_remote_code=True,
                    cache_dir=str(cache_dir),
                    token=settings.hf_token,
                )
                model = AutoModelForSeq2SeqLM.from_pretrained(
                    repo_id,
                    trust_remote_code=True,
                    cache_dir=str(cache_dir),
                    token=settings.hf_token,
                )
                model = model.to(device)
                model.eval()
            except Exception as exc:
                logger.exception("Failed to load model", extra={"direction": direction.value})
                raise ModelLoadError(direction=direction.value, reason=str(exc)) from exc

            load_time_ms = round((time.perf_counter() - started_at) * 1000)
            loaded = LoadedModel(tokenizer=tokenizer, model=model, device=device)
            self._models[direction] = loaded
            logger.info(
                "Model loaded successfully",
                extra={"direction": direction.value, "load_time_ms": load_time_ms},
            )
            return loaded

    def is_loaded(self, direction: ModelDirection) -> bool:
        return direction in self._models


def get_model_loader() -> ModelLoader:
    return ModelLoader()
