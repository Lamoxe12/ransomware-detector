"""shared in-memory event store"""
from collections import deque

# keep last 100 events
events = deque(maxlen=100)
