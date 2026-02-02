# -*- coding: utf-8 -*-
"""Admin views."""
import datetime as dt
from flask import render_template, jsonify, request
from flask_jwt_extended import current_user, jwt_required
from sqlalchemy import func, desc

from conduit.database import db
from conduit.user.models import User
from .models import SystemLog
from . import admin


def admin_required(fn):
    """Decorator to require admin access."""
    @jwt_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


@admin.route('/')
@admin_required
def dashboard():
    """Admin dashboard with monitoring and user management."""
    return render_template('admin/dashboard.html')


@admin.route('/api/monitoring/top-slow-endpoints')
@admin_required
def get_top_slow_endpoints():
    """Get top 10 slowest endpoints."""
    top_endpoints = db.session.query(
        SystemLog.endpoint,
        SystemLog.method,
        func.avg(SystemLog.latency).label('avg_latency'),
        func.count(SystemLog.id).label('request_count')
    ).group_by(SystemLog.endpoint, SystemLog.method)
    .order_by(desc('avg_latency'))
    .limit(10)
    .all()
    
    result = []
    for endpoint, method, avg_latency, request_count in top_endpoints:
        result.append({
            'endpoint': endpoint,
            'method': method,
            'avg_latency': round(avg_latency * 1000, 2),  # Convert to milliseconds
            'request_count': request_count
        })
    
    return jsonify(result)


@admin.route('/api/monitoring/recent-error-rate')
@admin_required
def get_recent_error_rate():
    """Get error rate for the last 5 minutes."""
    five_minutes_ago = dt.datetime.utcnow() - dt.timedelta(minutes=5)
    
    total_requests = db.session.query(func.count(SystemLog.id))
    .filter(SystemLog.request_time >= five_minutes_ago)
    .scalar()
    
    error_requests = db.session.query(func.count(SystemLog.id))
    .filter(SystemLog.request_time >= five_minutes_ago)
    .filter(SystemLog.status_code >= 400)
    .scalar()
    
    error_rate = (error_requests / total_requests) * 100 if total_requests > 0 else 0
    
    return jsonify({
        'error_rate': round(error_rate, 2),
        'total_requests': total_requests,
        'error_requests': error_requests
    })


@admin.route('/api/users')
@admin_required
def get_users():
    """Get list of users for management."""
    users = User.query.all()
    
    result = []
    for user in users:
        result.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'is_admin': user.is_admin,
            'is_shadow_banned': user.is_shadow_banned,
            'created_at': user.created_at
        })
    
    return jsonify(result)


@admin.route('/api/users/<int:user_id>/shadow-ban', methods=['PUT'])
@admin_required
def toggle_shadow_ban(user_id):
    """Toggle shadow ban status for a user."""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        return jsonify({'error': 'Cannot ban yourself'}), 400
    
    user.is_shadow_banned = not user.is_shadow_banned
    user.save()
    
    return jsonify({
        'id': user.id,
        'is_shadow_banned': user.is_shadow_banned
    })


@admin.route('/api/users/<int:user_id>/admin', methods=['PUT'])
@admin_required
def toggle_admin(user_id):
    """Toggle admin status for a user."""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        return jsonify({'error': 'Cannot change your own admin status'}), 400
    
    user.is_admin = not user.is_admin
    user.save()
    
    return jsonify({
        'id': user.id,
        'is_admin': user.is_admin
    })
