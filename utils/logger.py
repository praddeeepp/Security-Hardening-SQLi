"""
Security logging utilities using MySQL database.
All attack logs are stored dynamically in the database.
"""

from utils.db import log_attack_to_db, get_attack_logs, get_attack_statistics
from flask import request


def log_attack(ip_address, payload, attack_type):
    """
    Log security attack to MySQL database.
    
    Args:
        ip_address: IP address of the attacker
        payload: The malicious payload
        attack_type: Type of attack detected
    """
    try:
        user_agent = request.headers.get('User-Agent', 'Unknown')
        referer = request.headers.get('Referer', '')
        
        log_attack_to_db(
            ip_address=ip_address,
            attack_type=attack_type,
            payload=payload,
            user_agent=user_agent,
            referer=referer
        )
    except Exception as e:
        print(f"Error logging attack: {e}")


def read_logs(attack_type=None, ip_address=None, date_from=None, date_to=None, limit=100):
    """
    Read attack logs from MySQL database with optional filtering.
    
    Args:
        attack_type: Filter by attack type (e.g., "SQL Injection", "XSS")
        ip_address: Filter by IP address
        date_from: Filter from date (YYYY-MM-DD format)
        date_to: Filter to date (YYYY-MM-DD format)
        limit: Maximum number of records to return (default: 100)
        
    Returns:
        List of log dictionaries
    """
    try:
        logs = get_attack_logs(
            attack_type=attack_type,
            ip_address=ip_address,
            date_from=date_from,
            date_to=date_to,
            limit=limit
        )
        
        # Format logs for display
        formatted_logs = []
        for log in logs:
            formatted_logs.append({
                'id': log['id'],
                'time': log['created_at'].strftime('%Y-%m-%d %H:%M:%S') if log['created_at'] else 'N/A',
                'ip': log['ip_address'],
                'type': log['attack_type'],
                'payload': log['payload'],
                'user_agent': log.get('user_agent', 'N/A'),
                'referer': log.get('referer', 'N/A')
            })
        
        return formatted_logs
    except Exception as e:
        print(f"Error reading logs: {e}")
        return []


def get_statistics():
    """
    Get dashboard statistics for attack logs.
    
    Returns:
        Dictionary with statistics
    """
    try:
        return get_attack_statistics()
    except Exception as e:
        print(f"Error getting statistics: {e}")
        return {
            'total': 0,
            'sqli_count': 0,
            'xss_count': 0,
            'recent_24h': 0,
            'top_ips': []
        }
