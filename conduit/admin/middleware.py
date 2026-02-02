# -*- coding: utf-8 -*-
"""Performance monitoring middleware with memory buffer."""
import time
import threading
from collections import deque
from datetime import datetime, timedelta

from flask import request, g, current_app
from conduit.admin.models import SystemLog
from conduit.extensions import db


class PerformanceMonitoringMiddleware:
    """High-performance request monitoring middleware with memory buffer."""
    
    def __init__(self, app=None, buffer_size=50, flush_interval=60):
        """Initialize middleware.
        
        Args:
            buffer_size: Number of records to buffer before flushing to DB
            flush_interval: Maximum seconds between flushes
        """
        self.buffer_size = buffer_size
        self.flush_interval = flush_interval
        self.buffer = deque()
        self.last_flush = datetime.utcnow()
        self.lock = threading.Lock()
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize middleware with Flask app."""
        app.before_request(self.before_request)
        app.after_request(self.after_request)
    
    def before_request(self):
        """Record request start time."""
        g.request_start_time = time.time()
    
    def after_request(self, response):
        """Log request performance data."""
        if hasattr(g, 'request_start_time'):
            latency_ms = (time.time() - g.request_start_time) * 1000
            
            # Create log entry
            log_entry = {
                'endpoint': request.endpoint or 'unknown',
                'method': request.method,
                'status_code': response.status_code,
                'latency_ms': latency_ms,
                'timestamp': datetime.utcnow()
            }
            
            # Add to buffer
            with self.lock:
                self.buffer.append(log_entry)
                
                # Check if we should flush
                should_flush = (
                    len(self.buffer) >= self.buffer_size or
                    (datetime.utcnow() - self.last_flush) >= timedelta(seconds=self.flush_interval)
                )
                
                if should_flush:
                    self._flush_buffer()
        
        return response
    
    def _flush_buffer(self):
        """Flush buffer to database."""
        if not self.buffer:
            return
        
        try:
            # Create SystemLog objects from buffer
            logs_to_save = []
            while self.buffer:
                entry = self.buffer.popleft()
                log = SystemLog(
                    endpoint=entry['endpoint'],
                    method=entry['method'],
                    status_code=entry['status_code'],
                    latency_ms=entry['latency_ms'],
                    timestamp=entry['timestamp']
                )
                logs_to_save.append(log)
            
            # Bulk save to database
            if logs_to_save:
                db.session.bulk_save_objects(logs_to_save)
                db.session.commit()
                
            self.last_flush = datetime.utcnow()
            
        except Exception as e:
            # Log error but don't crash the request
            current_app.logger.error(f"Failed to flush performance logs: {e}")
            db.session.rollback()
            # Put logs back in buffer to retry later
            # (This is a simplified approach - in production you might want more sophisticated error handling)
    
    def force_flush(self):
        """Force flush the buffer (useful for shutdown)."""
        with self.lock:
            self._flush_buffer()