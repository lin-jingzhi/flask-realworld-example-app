# -*- coding: utf-8 -*-
"""Admin Blueprint for user governance and performance monitoring."""
from datetime import datetime, timedelta

from flask import Blueprint, render_template, jsonify, request, abort
from flask_jwt_extended import jwt_required, current_user
from sqlalchemy import func, desc

from conduit.user.models import User
from conduit.profile.models import UserProfile
from conduit.admin.models import SystemLog
from conduit.extensions import db


blueprint = Blueprint('admin', __name__, url_prefix='/admin', template_folder='templates')


def admin_required(f):
    """Decorator to require admin privileges."""
    def decorated_function(*args, **kwargs):
        if not current_user:
            abort(403)
        if not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


@blueprint.before_request
@jwt_required
def before_request():
    """Ensure admin access for all admin routes."""
    if not current_user.is_admin:
        abort(403)


@blueprint.route('/')
@jwt_required
def dashboard():
    """Admin dashboard with monitoring data."""
    if not current_user.is_admin:
        abort(403)
        
    # Get performance statistics for the last 24 hours
    performance_stats = SystemLog.get_performance_stats(hours=24)
    
    # Get status code distribution
    status_distribution = SystemLog.get_status_code_distribution(hours=24)
    
    # Get recent error logs
    recent_errors = SystemLog.get_error_logs(hours=24, limit=10)
    
    # Get slow requests (over 1000ms)
    slow_requests = SystemLog.get_slow_requests(threshold_ms=1000, hours=24, limit=10)
    
    # Get top endpoints by request count
    top_endpoints = db.session.query(
        SystemLog.path,
        func.count(SystemLog.id).label('request_count'),
        func.avg(SystemLog.duration_ms).label('avg_duration')
    ).filter(
        SystemLog.timestamp >= datetime.utcnow() - timedelta(hours=24)
    ).group_by(
        SystemLog.path
    ).order_by(
        desc('request_count')
    ).limit(10).all()
    
    # Calculate error rate
    total_requests = sum(item.request_count for item in top_endpoints)
    error_requests = sum(item['count'] for item in status_distribution if item['status_code'] >= 400)
    error_rate = (error_requests / total_requests * 100) if total_requests > 0 else 0
    
    return render_template('admin/dashboard.html',
                         performance_stats=performance_stats,
                         status_distribution=status_distribution,
                         recent_errors=recent_errors,
                         slow_requests=slow_requests,
                         top_endpoints=top_endpoints,
                         error_rate=error_rate)


@blueprint.route('/users')
@jwt_required
def users():
    """User management page."""
    if not current_user.is_admin:
        abort(403)
    return render_template('admin/users.html')


@blueprint.route('/api/users')
@jwt_required
def api_users():
    """API endpoint to get all users with their profiles."""
    if not current_user.is_admin:
        abort(403)
    
    users = db.session.query(User, UserProfile).join(UserProfile).all()
    
    user_list = []
    for user, profile in users:
        user_data = {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'created_at': user.created_at.isoformat(),
            'is_admin': user.is_admin,
            'is_shadow_banned': user.is_shadow_banned,
            'bio': profile.bio,
            'profile_image': profile.image,
            'following_count': len(profile.follows),
            'followers_count': len(profile.followed_by)
        }
        user_list.append(user_data)
    
    return jsonify({'users': user_list})


@blueprint.route('/api/users/<int:user_id>/toggle-shadow-ban', methods=['POST'])
@jwt_required
def toggle_shadow_ban(user_id):
    """Toggle shadow ban status for a user."""
    if not current_user.is_admin:
        abort(403)
    
    # Prevent admin from shadow banning themselves
    if current_user.id == user_id:
        return jsonify({'error': 'Cannot modify your own account'}), 400
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Toggle shadow ban status
    user.is_shadow_banned = not user.is_shadow_banned
    user.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        
        # Log the action
        log_entry = SystemLog(
            timestamp=datetime.utcnow(),
            method='POST',
            path=f'/admin/api/users/{user_id}/toggle-shadow-ban',
            status_code=200,
            duration_ms=0,  # Admin action, no request timing
            remote_addr=request.remote_addr,
            user_agent=request.headers.get('User-Agent', '')[:200],
            error_message=f"Admin {current_user.username} {'shadow banned' if user.is_shadow_banned else 'unbanned'} user {user.username}"
        )
        db.session.add(log_entry)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'is_shadow_banned': user.is_shadow_banned,
            'message': f"User {'shadow banned' if user.is_shadow_banned else 'unbanned'} successfully"
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@blueprint.route('/api/monitoring-data')
@jwt_required
def monitoring_data():
    """API endpoint for monitoring dashboard data."""
    if not current_user.is_admin:
        abort(403)
    
    # Get time range from query parameters
    hours = request.args.get('hours', 24, type=int)
    
    # Get performance statistics
    performance_stats = SystemLog.get_performance_stats(hours=hours)
    
    # Get status code distribution
    status_distribution = SystemLog.get_status_code_distribution(hours=hours)
    
    # Get recent error logs
    recent_errors = SystemLog.get_error_logs(hours=hours, limit=20)
    
    # Get slow requests
    slow_requests = SystemLog.get_slow_requests(threshold_ms=1000, hours=hours, limit=20)
    
    # Format data for frontend
    monitoring_data = {
        'performance_stats': performance_stats,
        'status_counts': status_distribution,
        'latency_data': [
            {
                'path': log.path,
                'duration_ms': log.duration_ms,
                'timestamp': log.timestamp.isoformat(),
                'status_code': log.status_code
            }
            for log in slow_requests
        ],
        'recent_errors': [
            {
                'path': log.path,
                'status_code': log.status_code,
                'timestamp': log.timestamp.isoformat(),
                'error_message': log.error_message
            }
            for log in recent_errors
        ],
        'time_range': f'{hours}h'
    }
    
    return jsonify(monitoring_data)


@blueprint.route('/api/cleanup-logs', methods=['POST'])
@jwt_required
def cleanup_logs():
    """Clean up old monitoring logs."""
    if not current_user.is_admin:
        abort(403)
    
    days = request.json.get('days', 30) if request.json else 30
    
    try:
        deleted_count = SystemLog.cleanup_old_logs(days=days)
        
        return jsonify({
            'success': True,
            'deleted_count': deleted_count,
            'message': f'Cleaned up {deleted_count} old log entries'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500