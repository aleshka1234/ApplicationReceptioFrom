import uuid
import random
import time
from dataclasses import dataclass
from typing import Dict

from backend import schemas


@dataclass
class CaptchaItem:
    answer: str
    expires_at: float


_store: Dict[str, CaptchaItem] = {}
_TTL_SECONDS = 300


def generate_captcha() -> schemas.CaptchaOut:
    _cleanup()
    a = random.randint(1, 9)
    b = random.randint(1, 9)
    op = random.choice(["+", "-"])
    question = f"{a} {op} {b} = ?"
    if op == "+":
        ans = a + b
    else:
        ans = a - b
    cid = str(uuid.uuid4())
    _store[cid] = CaptchaItem(answer=str(ans), expires_at=time.time() + _TTL_SECONDS)
    return schemas.CaptchaOut(id=cid, question=question)


def verify_captcha(captcha_id: str, answer: str) -> bool:
    item = _store.pop(captcha_id, None)
    if not item:
        return False
    if item.expires_at < time.time():
        return False
    return item.answer.strip() == answer.strip()


def _cleanup() -> None:
    now = time.time()
    expired = [k for k, v in _store.items() if v.expires_at < now]
    for k in expired:
        _store.pop(k, None)