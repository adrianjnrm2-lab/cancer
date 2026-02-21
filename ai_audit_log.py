"""
Audit Log System Module
Tracks all system actions, user interactions, and model operations
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, List
import threading


class AuditLogger:
    """Thread-safe audit logging system"""
    
    def __init__(self, log_file: str = "config/audit_log.json"):
        """
        Initialize audit logger
        
        Args:
            log_file: Path to audit log file
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        
        # Initialize log file if it doesn't exist
        if not self.log_file.exists():
            self._initialize_log_file()
    
    def _initialize_log_file(self):
        """Initialize audit log file with empty log"""
        initial_log = {
            "created_at": datetime.now().isoformat(),
            "system": "AI Cancer Simulator",
            "version": "1.0",
            "logs": []
        }
        with open(self.log_file, 'w') as f:
            json.dump(initial_log, f, indent=2)
    
    def log_action(
        self,
        action: str,
        user: str = "system",
        details: Optional[Dict[str, Any]] = None,
        severity: str = "info"
    ) -> Dict:
        """
        Log an action to the audit log
        
        Args:
            action: Description of action performed
            user: User who performed action (default: system)
            details: Additional details about the action
            severity: Severity level (info, warning, error, critical)
            
        Returns:
            The logged entry dict
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "user": user,
            "severity": severity,
            "details": details or {}
        }
        
        with self._lock:
            try:
                # Read current log
                with open(self.log_file, 'r') as f:
                    log_data = json.load(f)
                
                # Append new entry
                log_data["logs"].append(entry)
                
                # Keep latest 10,000 entries to prevent huge files
                if len(log_data["logs"]) > 10000:
                    log_data["logs"] = log_data["logs"][-10000:]
                
                # Write back
                with open(self.log_file, 'w') as f:
                    json.dump(log_data, f, indent=2)
                
            except Exception as e:
                print(f"[ERROR] Failed to write audit log: {e}")
        
        return entry
    
    def get_logs(
        self,
        limit: int = 100,
        user_filter: Optional[str] = None,
        action_filter: Optional[str] = None,
        severity_filter: Optional[str] = None
    ) -> List[Dict]:
        """
        Retrieve logs with optional filtering
        
        Args:
            limit: Maximum number of logs to return
            user_filter: Filter by user
            action_filter: Filter by action (substring match)
            severity_filter: Filter by severity level
            
        Returns:
            List of log entries
        """
        try:
            with open(self.log_file, 'r') as f:
                log_data = json.load(f)
            
            logs = log_data.get("logs", [])
            
            # Apply filters
            if user_filter:
                logs = [l for l in logs if l["user"] == user_filter]
            if action_filter:
                logs = [l for l in logs if action_filter.lower() in l["action"].lower()]
            if severity_filter:
                logs = [l for l in logs if l["severity"] == severity_filter]
            
            # Return most recent first, limited to limit
            return logs[-limit:][::-1]
        
        except Exception as e:
            print(f"[ERROR] Failed to read audit log: {e}")
            return []
    
    def get_summary_stats(self) -> Dict:
        """Get summary statistics from audit log"""
        try:
            with open(self.log_file, 'r') as f:
                log_data = json.load(f)
            
            logs = log_data.get("logs", [])
            
            # Count by severity
            severity_counts = {}
            user_counts = {}
            action_counts = {}
            
            for log in logs:
                severity = log.get("severity", "unknown")
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
                
                user = log.get("user", "unknown")
                user_counts[user] = user_counts.get(user, 0) + 1
                
                action = log.get("action", "unknown")
                action_counts[action] = action_counts.get(action, 0) + 1
            
            return {
                "total_logs": len(logs),
                "by_severity": severity_counts,
                "by_user": user_counts,
                "by_action": action_counts,
                "earliest_log": logs[0]["timestamp"] if logs else None,
                "latest_log": logs[-1]["timestamp"] if logs else None
            }
        
        except Exception as e:
            print(f"[ERROR] Failed to generate audit summary: {e}")
            return {}
    
    def export_logs(self, output_file: str, start_date: Optional[str] = None, end_date: Optional[str] = None):
        """Export logs to separate file for analysis"""
        try:
            with open(self.log_file, 'r') as f:
                log_data = json.load(f)
            
            logs = log_data.get("logs", [])
            
            # Filter by date if provided
            if start_date:
                logs = [l for l in logs if l["timestamp"] >= start_date]
            if end_date:
                logs = [l for l in logs if l["timestamp"] <= end_date]
            
            output_data = {
                "exported_at": datetime.now().isoformat(),
                "total_entries": len(logs),
                "logs": logs
            }
            
            with open(output_file, 'w') as f:
                json.dump(output_data, f, indent=2)
            
            return True
        
        except Exception as e:
            print(f"[ERROR] Failed to export logs: {e}")
            return False


# Global audit logger instance
_audit_logger = AuditLogger()


def get_audit_logger() -> AuditLogger:
    """Get or create the global audit logger instance"""
    global _audit_logger
    return _audit_logger


def log_user_action(action: str, user: str = "user", details: Optional[Dict] = None):
    """Convenience function to log user action"""
    return get_audit_logger().log_action(action, user=user, details=details, severity="info")


def log_system_action(action: str, details: Optional[Dict] = None):
    """Convenience function to log system action"""
    return get_audit_logger().log_action(action, user="system", details=details, severity="info")


def log_error(action: str, error_msg: str, user: str = "system"):
    """Convenience function to log error"""
    return get_audit_logger().log_action(
        f"{action}: {error_msg}",
        user=user,
        severity="error"
    )


def log_prediction(prediction_data: Dict):
    """Log a model prediction"""
    return get_audit_logger().log_action(
        "Model Prediction Executed",
        user="system",
        details=prediction_data,
        severity="info"
    )
