# -*- coding: utf-8 -*-
"""Performance monitoring middleware with threading-safe memory buffering."""
import threading
import time
from collections import deque
from datetime import datetime
from flask import request, g, current_app
from sqlalchemy import event
from sqlalchemy.engine import Engine

from conduit.extensions import db
from conduit.admin.models import SystemLog


class RequestMonitorMiddleware:
    """Middleware for monitoring HTTP requests with memory buffering and bulk operations."""
    
    def __init__(self, app=None):
        self.app = app
        self.buffer = deque()
        self.lock = threading.Lock()
        self.bulk_size = 50
        self.last_flush = time.time()
        self.flush_interval = 30  # seconds
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize the middleware with the Flask app."""
        self.app = app
        
        # Register before request handler
        app.before_request(self.before_request)
        
        # Register teardown request handler
        app.teardown_request(self.teardown_request)
        
        # Register database query monitoring
        event.listen(Engine, "before_cursor_execute", self.before_cursor_execute)
        event.listen(Engine, "after_cursor_execute", self.after_cursor_execute)
        
        app.extensions = getattr(app, 'extensions', {})
        app.extensions['request_monitor'] = self
    
    def before_request(self):
        """Record request start time and initialize monitoring data."""
        g.start_time = time.time()
        g.query_count = 0
        g.query_time = 0
        g.request_path = request.path
        g.request_method = request.method
        g.remote_addr = request.remote_addr or request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    
    def teardown_request(self, exception):
        """Process request completion and buffer monitoring data."""
        if not hasattr(g, 'start_time'):
            return
        
        try:
            # Calculate request duration
            duration = time.time() - g.start_time
            
            # Get response status code
            status_code = getattr(g, 'status_code', 500 if exception else 200)
            
            # Create monitoring data
            log_data = {
                'timestamp': datetime.utcnow(),
                'method': g.request_method,
                'path': g.request_path,
                'status_code': status_code,
                'duration_ms': int(duration * 1000),
                'query_count': getattr(g, 'query_count', 0),
                'query_time_ms': int(getattr(g, 'query_time', 0) * 1000),
                'remote_addr': g.remote_addr,
                'user_agent': request.headers.get('User-Agent', '')[:200],
                'error_message': str(exception)[:500] if exception else None
            }
            
            # Add to buffer with thread safety
            with self.lock:
                self.buffer.append(log_data)
                
                # Check if we should flush to database
                should_flush = (
                    len(self.buffer) >= self.bulk_size or
                    (time.time() - self.last_flush) > self.flush_interval
                )
            
            # Flush outside of lock to avoid blocking
            if should_flush:
                self.flush_buffer()
                
        except Exception as e:
            # Log middleware errors but don't break the request
            current_app.logger.error(f"Middleware error: {e}")
    
    def before_cursor_execute(self, conn, cursor, statement, parameters, context, executemany):
        """Record database query start time."""
        if hasattr(g, 'query_start_time'):
            g.query_start_time = time.time()
    
    def after_cursor_execute(self, conn, cursor, statement, parameters, context, executemany):
        """Record database query completion."""
        if hasattr(g, 'query_start_time'):
            duration = time.time() - g.query_start_time
            g.query_count = getattr(g, 'query_count', 0) + 1
            g.query_time = getattr(g, 'query_time', 0) + duration
    
    def flush_buffer(self):
        """Flush buffered monitoring data to database using bulk operations."""
        try:
            # Get current buffer contents
            with self.lock:
                if not self.buffer:
                    return
                
                # Copy buffer and clear it
                logs_to_save = list(self.buffer)
                self.buffer.clear()
                self.last_flush = time.time()
            
            # Bulk insert using SQLAlchemy
            if logs_to_save:
                log_objects = []
                for log_data in logs_to_save:
                    log_obj = SystemLog(**log_data)
                    log_objects.append(log_obj)
                
                # Bulk save objects
                db.session.bulk_save_objects(log_objects)
                db.session.commit()
                
                current_app.logger.info(f"Flushed {len(log_objects)} monitoring logs to database")
                
        except Exception as e:
            # Log flush errors but don't break the application
            current_app.logger.error(f"Failed to flush monitoring buffer: {e}")
            db.session.rollback()
    
    def force_flush(self):
        """Force flush all buffered data (useful for shutdown)."""
        self.flush_buffer()


def set_status_code(response):
    """Helper function to set status code in g object."""
    if hasattr(g, 'status_code'):
        g.status_code = response.status_code
    return response