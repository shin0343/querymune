from collections import OrderedDict
from pathlib import Path
from threading import Lock
from typing import Protocol

import numpy as np
import onnxruntime as ort
from numpy.typing import NDArray
from tokenizers import Tokenizer

MINILM = "sentence-transformers/all-MiniLM-L6-v2@1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
Vectors = NDArray[np.float32]


class Embedder(Protocol):
    name: str

    def encode(self, texts: list[str]) -> Vectors: ...


class MiniLM:
    name = MINILM

    def __init__(self, path: Path):
        self.tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=256)
        self.tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(path / "model.onnx"),
            options,
            providers=["CPUExecutionProvider"],
        )
        self.cache: OrderedDict[tuple[str, ...], Vectors] = OrderedDict()
        self.lock = Lock()

    def encode(self, texts: list[str]) -> Vectors:
        key = tuple(texts)
        with self.lock:
            cached = self.cache.get(key)
            if cached is not None:
                self.cache.move_to_end(key)
                return cached.copy()
            encoded = self.tokenizer.encode_batch(texts)
            ids = np.array([item.ids for item in encoded], dtype=np.int64)
            mask = np.array([item.attention_mask for item in encoded], dtype=np.int64)
            type_ids = np.array([item.type_ids for item in encoded], dtype=np.int64)
            hidden = self.session.run(
                None,
                {"input_ids": ids, "attention_mask": mask, "token_type_ids": type_ids},
            )[0]
            pooled = (hidden * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
            norms = np.linalg.norm(pooled, axis=1, keepdims=True)
            if pooled.shape != (len(texts), 384) or not np.all(np.isfinite(norms) & (norms > 0)):
                raise ValueError("Invalid MiniLM embedding")
            normalized = np.ascontiguousarray(pooled / norms, dtype=np.float32)
            self.cache[key] = normalized
            if len(self.cache) > 256:
                self.cache.popitem(last=False)
            return normalized.copy()
