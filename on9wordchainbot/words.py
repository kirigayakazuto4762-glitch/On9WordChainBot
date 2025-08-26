import asyncio
import logging
from typing import List, Optional, Iterable

# Try to import DAWG; if unavailable, provide a simple fallback
try:
    from dawg import CompletionDAWG as _CompletionDAWG
except ImportError:
    try:
        from DAWG import CompletionDAWG as _CompletionDAWG
    except ImportError:
        class _CompletionDAWG:
            def __init__(self, words: Iterable[str]) -> None:
                self._words = set(words)

            def keys(self, prefix: Optional[str] = None):
                if prefix:
                    return [w for w in self._words if w.startswith(prefix)]
                return list(self._words)

            def __contains__(self, word: str) -> bool:
                return word in self._words

# Expose a uniform name regardless of backend
CompletionDAWG = _CompletionDAWG

from .constants import WORDLIST_SOURCE

logger = logging.getLogger(__name__)


class Words:
    # Directed acyclic word graph (DAWG)
    dawg: CompletionDAWG
    count: int

    @staticmethod
    async def update() -> None:
        # Words retrieved from online repo and database table with additional approved words
        logger.info("Retrieving words")

        async def get_words_from_source() -> List[str]:
            from . import session

            async with session.get(WORDLIST_SOURCE) as resp:
                return (await resp.text()).splitlines()

        async def get_words_from_db() -> List[str]:
            from . import pool

            async with pool.acquire() as conn:
                res = await conn.fetch("SELECT word from wordlist WHERE accepted;")
                return [row[0] for row in res]

        source_task = asyncio.create_task(get_words_from_source())
        db_task = asyncio.create_task(get_words_from_db())
        wordlist = (await source_task) + (await db_task)

        logger.info("Processing words")

        wordlist = [w.lower() for w in wordlist if w.isalpha()]
        Words.dawg = CompletionDAWG(wordlist)
        Words.count = len(Words.dawg.keys())

        logger.info("DAWG updated")
