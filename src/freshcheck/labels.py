from types import MappingProxyType

from .config import read_config

CLASS_ID = MappingProxyType(read_config("classes.yaml"))
if sorted(CLASS_ID.values()) != list(range(6)):
    raise ValueError("Expected six distinct class IDs from 0 through 5")
LABELS = tuple(sorted(CLASS_ID, key=CLASS_ID.get))
