from collections import defaultdict
from copy import deepcopy

from motor.motor_asyncio import AsyncIOMotorClient as _mongo_client_
from pymongo import MongoClient

import config
from ..logging import LOGGER


class _LocalCursor:
    def __init__(self, documents):
        self._documents = documents

    def __aiter__(self):
        self._iterator = iter(self._documents)
        return self

    async def __anext__(self):
        try:
            return deepcopy(next(self._iterator))
        except StopIteration as exc:
            raise StopAsyncIteration from exc

    async def to_list(self, length=None):
        return deepcopy(self._documents[:length] if length else self._documents)


class _LocalCollection:
    def __init__(self):
        self._documents = []

    @staticmethod
    def _matches(document, query):
        for key, expected in query.items():
            value = document.get(key)
            if isinstance(expected, dict):
                if "$gt" in expected and not value > expected["$gt"]:
                    return False
                if "$lt" in expected and not value < expected["$lt"]:
                    return False
            elif value != expected:
                return False
        return True

    def _find_one(self, query):
        return next((doc for doc in self._documents if self._matches(doc, query)), None)

    async def find_one(self, query):
        document = self._find_one(query)
        return deepcopy(document) if document else None

    def find(self, query):
        return _LocalCursor([doc for doc in self._documents if self._matches(doc, query)])

    async def insert_one(self, document):
        self._documents.append(deepcopy(document))
        return None

    async def update_one(self, query, update, upsert=False):
        document = self._find_one(query)
        if document is None:
            if not upsert:
                return None
            document = deepcopy(query)
            self._documents.append(document)
        for key, value in update.get("$set", {}).items():
            document[key] = deepcopy(value)
        for key, value in update.get("$inc", {}).items():
            document[key] = document.get(key, 0) + value
        return None

    async def delete_one(self, query):
        self._documents[:] = [doc for doc in self._documents if not self._matches(doc, query)]
        return None


class _LocalDatabase:
    def __init__(self):
        self._collections = defaultdict(_LocalCollection)

    def __getattr__(self, name):
        return self._collections[name]


class _LocalSyncCollection:
    def __init__(self, collection):
        self._collection = collection

    def find_one(self, query):
        return deepcopy(self._collection._find_one(query))

    def update_one(self, query, update, upsert=False):
        document = self._collection._find_one(query)
        if document is None and upsert:
            document = deepcopy(query)
            self._collection._documents.append(document)
        if document is not None:
            for key, value in update.get("$set", {}).items():
                document[key] = deepcopy(value)
        return None


class _LocalSyncDatabase:
    def __init__(self, database):
        self._database = database

    def __getattr__(self, name):
        return _LocalSyncCollection(getattr(self._database, name))

    def command(self, name):
        if name == "dbstats":
            return {"dataSize": 0, "storageSize": 0, "objects": 0, "collections": 0}
        return {"opcounters": {"query": 0}, "uptime": 0}


if config.MONGO_DB_URI:
    _mongo_async_ = _mongo_client_(config.MONGO_DB_URI)
    _mongo_sync_ = MongoClient(config.MONGO_DB_URI)
    # Keep the existing database name so a deployment does not lose its
    # playlists, served chats, settings, and assistant records on upgrade.
    mongodb = _mongo_async_.Yukki
    pymongodb = _mongo_sync_.Yukki
else:
    # Never start a Telegram client or connect to an embedded third-party
    # database during import. This fallback keeps commands responsive while
    # allowing MongoDB-backed persistence to be enabled through Railway.
    LOGGER(__name__).warning(
        "MONGO_DB_URI is not configured; using temporary local storage."
    )
    _local_database = _LocalDatabase()
    mongodb = _local_database
    pymongodb = _LocalSyncDatabase(_local_database)
