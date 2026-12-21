"""CRUD operations for the AAC animal shelter MongoDB collection."""

import logging
import os
from collections.abc import Mapping
from typing import Any

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.errors import PyMongoError

logger = logging.getLogger(__name__)


class AnimalShelter:
    """Create, read, update, and delete AAC animal records."""

    def __init__(
        self,
        username: str,
        password: str,
        database: str = "AAC",
        collection: str = "animals",
        uri: str | None = None,
        auth_source: str = "admin",
    ) -> None:
        if not username or not password:
            raise ValueError("MongoDB username and password are required.")
        if not database or not collection:
            raise ValueError("Database and collection names are required.")

        mongo_uri = uri or os.environ.get(
            "MONGODB_URI",
            "mongodb://localhost:27017",
        )

        self.client = MongoClient(
            mongo_uri,
            username=username,
            password=password,
            authSource=auth_source,
        )
        self.collection: Collection = self.client[database][collection]

    def create(self, data: Mapping[str, Any]) -> bool:
        """Insert one document; return True if MongoDB acknowledges it."""
        if not isinstance(data, Mapping) or not data:
            logger.error("Create requires a non-empty document mapping.")
            return False

        try:
            result = self.collection.insert_one(dict(data))
            return result.acknowledged
        except PyMongoError:
            logger.exception("Could not insert document.")
            return False

    def read(self, query: Mapping[str, Any]) -> list[dict[str, Any]]:
        """Return documents matching a MongoDB query."""
        if not isinstance(query, Mapping):
            raise TypeError("Read query must be a mapping.")

        try:
            return list(self.collection.find(dict(query)))
        except PyMongoError:
            logger.exception("Could not read documents.")
            raise

    def update(
        self,
        query: Mapping[str, Any],
        changes: Mapping[str, Any],
    ) -> int:
        """Apply MongoDB update operators; return the number modified."""
        if not isinstance(query, Mapping) or not isinstance(changes, Mapping):
            logger.error("Update query and changes must be mappings.")
            return 0
        if not changes:
            logger.error("Update changes cannot be empty.")
            return 0

        try:
            result = self.collection.update_many(dict(query), dict(changes))
            return result.modified_count
        except PyMongoError:
            logger.exception("Could not update documents.")
            return 0

    def delete(self, query: Mapping[str, Any]) -> int:
        """Delete matching documents; return the number deleted."""
        if not isinstance(query, Mapping):
            logger.error("Delete query must be a mapping.")
            return 0

        try:
            result = self.collection.delete_many(dict(query))
            return result.deleted_count
        except PyMongoError:
            logger.exception("Could not delete documents.")
            return 0

    def close(self) -> None:
        """Close the MongoDB client connection."""
        self.client.close()