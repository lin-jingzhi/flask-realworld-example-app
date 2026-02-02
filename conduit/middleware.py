# -*- coding: utf-8 -*-
"""Middleware for request monitoring."""
import time
import threading
from datetime import datetime, timedelta
from collections import deque

from flask import request, g
from flask_jwt_extended import current_user

from conduit.database import db
from conduit.admin.models import SystemLog


class RequestMonitorMiddleware:
    """Middleware to monitor API requests with in-memory buffer."""

    def __init__(self, app=None, buffer_size=50, flush_interval=60):
        self.buffer = deque(maxlen=buffer_size)
        self.buffer_size = buffer_size
        self.flush_interval = flush_interval
        self.last_flush_time = datetime.utcnow()
        self.lock = threading.Lock()
        self.timer = None
        self.app = app
        
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """Initialize the middleware with the Flask app."""
        self.app = app
        app.before_request(self.before_request)
        app.after_request(self.after_request)
        app.teardown_appcontext(self.teardown_appcontext)
        
        # Start periodic flush timer
        self._start_periodic_flush()

    def before_request(self):
        """Record start time before request."""
        g.start_time = time.time()

    def after_request(self, response):
        """Record request metrics after request."""
        if hasattr(g, 'start_time'):
            latency = time.time() - g.start_time
            user_id = current_user.id if current_user else None
            
            log_entry = {
                'endpoint': request.path,
                'method': request.method,
                'status_code': response.status_code,
                'latency': latency,
                'user_id': user_id
            }
            
            self._add_to_buffer(log_entry)
            self._check_flush_conditions()
        
        return response

    def teardown_appcontext(self, exception):
        """Handle app context teardown."""
        if exception:
            # Log exceptions if needed
            pass
        # Stop the timer when app context is torn down
        self.stop()

    def _add_to_buffer(self, log_entry):
        """Add log entry to buffer in a thread-safe manner."""
        with self.lock:
            self.buffer.append(log_entry)

    def _check_flush_conditions(self):
        """Check if buffer needs to be flushed."""
        now = datetime.utcnow()
        
        with self.lock:
            buffer_full = len(self.buffer) >= self.buffer_size
            time_to_flush = (now - self.last_flush_time) >= timedelta(seconds=self.flush_interval)
            
            if buffer_full or time_to_flush:
                self._flush_buffer()

    def _flush_buffer(self):
        """Flush buffer to database in a thread-safe manner."""
        with self.lock:
            if not self.buffer:
                return
            
            # Create SystemLog objects from buffer
            log_objects = []
            for entry in list(self.buffer):
                log_obj = SystemLog(
                    endpoint=entry['endpoint'],
                    method=entry['method'],
                    status_code=entry['status_code'],
                    latency=entry['latency'],
                    user_id=entry['user_id']
                )
                log_objects.append(log_obj)
            
            # Bulk save to database with app context
            with self.app.app_context():
                db.session.bulk_save_objects(log_objects)
                db.session.commit()
            
            # Clear buffer
            self.buffer.clear()
            self.last_flush_time = datetime.utcnow()

    def _start_periodic_flush(self):
        """Start periodic flush timer."""
        def periodic_flush():
            # Ensure we have app context before checking flush conditions
            with self.app.app_context():
                self._check_flush_conditions()
            # Schedule next flush
            self.timer = threading.Timer(self.flush_interval, periodic_flush)
            self.timer.start()
        
        # Start the first flush
        self.timer = threading.Timer(self.flush_interval, periodic_flush)
        self.timer.start()

    def stop(self):
        """Stop the middleware and flush remaining buffer."""
        if self.timer:
            self.timer.cancel()
        self._flush_buffer()
