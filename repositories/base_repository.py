"""
repositories/base_repository.py - Abstract Base Class for Data Access in GramDoc.
Demonstrates:
  OOP PILLAR: ABSTRACTION
  - Uses Python's abc module (ABC, @abstractmethod) to define an abstract interface.
  - Hides SQL/database implementation details from caller services.
  - Any subclass MUST implement add, get_by_id, get_all, update, and delete.
"""

from abc import ABC, abstractmethod
from typing import Any
import sqlite3
from database import get_db_connection


class BaseRepository(ABC):
    """
    === OOP PILLAR: ABSTRACTION ===
    Abstract Base Class defining the contract for all repository operations.
    High-level services interact with this abstract interface without needing
    to know whether data is stored in SQLite, PostgreSQL, or an in-memory dictionary.
    """

    def __init__(self, db_path: str = None):
        self._db_path = db_path

    def _get_connection(self) -> sqlite3.Connection:
        """Helper method to obtain an active SQLite database connection."""
        return get_db_connection(self._db_path)

    @abstractmethod
    def add(self, entity: Any) -> int:
        """Insert a new entity and return its generated primary key ID."""
        pass

    @abstractmethod
    def get_by_id(self, entity_id: int) -> Any | None:
        """Retrieve a single entity by its primary key ID."""
        pass

    @abstractmethod
    def get_all(self) -> list[Any]:
        """Retrieve all entities of this type."""
        pass

    @abstractmethod
    def update(self, entity: Any) -> bool:
        """Persist modifications to an existing entity."""
        pass

    @abstractmethod
    def delete(self, entity_id: int) -> bool:
        """Remove an entity by its primary key ID."""
        pass
