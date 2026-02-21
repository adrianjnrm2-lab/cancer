"""
Patient Timeline Module
Creates and manages patient journey visualization data
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json


class PatientTimeline:
    """Manages patient clinical journey timeline"""
    
    def __init__(self, patient_id: str, diagnosis_date: Optional[str] = None):
        """
        Initialize patient timeline
        
        Args:
            patient_id: Unique patient identifier
            diagnosis_date: Patient diagnosis date (ISO format)
        """
        self.patient_id = patient_id
        self.diagnosis_date = diagnosis_date or datetime.now().isoformat()
        self.events = []
        self._add_diagnosis_event()
    
    def _add_diagnosis_event(self):
        """Add initial diagnosis event"""
        self.add_event(
            event_type="diagnosis",
            title="Diagnosis",
            description="Initial cancer diagnosis confirmed",
            date=self.diagnosis_date,
            severity="critical"
        )
    
    def add_event(
        self,
        event_type: str,
        title: str,
        description: str,
        date: str,
        severity: str = "info",
        additional_data: Optional[Dict] = None
    ) -> Dict:
        """
        Add event to patient timeline
        
        Args:
            event_type: Type of event (diagnosis, mutation, treatment, resistance, etc.)
            title: Event title
            description: Event description
            date: Event date (ISO format)
            severity: Severity level (info, warning, critical)
            additional_data: Additional event metadata
            
        Returns:
            The added event
        """
        event = {
            "event_id": len(self.events) + 1,
            "event_type": event_type,
            "title": title,
            "description": description,
            "date": date,
            "severity": severity,
            "additional_data": additional_data or {},
            "display_icon": self._get_icon_for_type(event_type),
            "display_color": self._get_color_for_type(event_type)
        }
        
        self.events.append(event)
        return event
    
    def add_mutation_event(
        self,
        mutation_type: str,
        mutation_name: str,
        confidence: float,
        date: Optional[str] = None
    ) -> Dict:
        """Add mutation detected event"""
        date = date or datetime.now().isoformat()
        return self.add_event(
            event_type="mutation",
            title=f"Mutation Detected: {mutation_name}",
            description=f"Type: {mutation_type}, Confidence: {confidence:.1%}",
            date=date,
            severity="warning",
            additional_data={
                "mutation_type": mutation_type,
                "mutation_name": mutation_name,
                "confidence": confidence
            }
        )
    
    def add_treatment_event(
        self,
        treatment_type: str,
        dose: str,
        expected_efficacy: float,
        date: Optional[str] = None
    ) -> Dict:
        """Add treatment started event"""
        date = date or datetime.now().isoformat()
        return self.add_event(
            event_type="treatment",
            title=f"Treatment Started: {treatment_type}",
            description=f"Dose: {dose}, Expected Efficacy: {expected_efficacy:.1%}",
            date=date,
            severity="info",
            additional_data={
                "treatment_type": treatment_type,
                "dose": dose,
                "expected_efficacy": expected_efficacy
            }
        )
    
    def add_resistance_event(
        self,
        resistance_type: str,
        resistance_score: float,
        affected_treatments: List[str],
        date: Optional[str] = None
    ) -> Dict:
        """Add resistance detected event"""
        date = date or datetime.now().isoformat()
        return self.add_event(
            event_type="resistance",
            title=f"Drug Resistance Predicted",
            description=f"Type: {resistance_type}, Risk Score: {resistance_score:.1%}",
            date=date,
            severity="critical",
            additional_data={
                "resistance_type": resistance_type,
                "resistance_score": resistance_score,
                "affected_treatments": affected_treatments
            }
        )
    
    def _get_icon_for_type(self, event_type: str) -> str:
        """Get icon class for event type"""
        icons = {
            "diagnosis": "bi-exclamation-circle",
            "mutation": "bi-dna",
            "treatment": "bi-capsule",
            "resistance": "bi-shield-exclamation",
            "checkpoint": "bi-check-circle",
            "milestone": "bi-flag"
        }
        return icons.get(event_type, "bi-circle")
    
    def _get_color_for_type(self, event_type: str) -> str:
        """Get color for event type"""
        colors = {
            "diagnosis": "#dc3545",  # Red
            "mutation": "#ff9800",   # Orange
            "treatment": "#4A90E2",  # Blue
            "resistance": "#dc3545", # Red
            "checkpoint": "#28a745", # Green
            "milestone": "#7B68EE"   # Purple
        }
        return colors.get(event_type, "#6c757d")  # Gray
    
    def get_timeline(self) -> Dict:
        """Get complete timeline data"""
        return {
            "patient_id": self.patient_id,
            "diagnosis_date": self.diagnosis_date,
            "total_events": len(self.events),
            "events": self.events,
            "duration_days": self._calculate_duration()
        }
    
    def _calculate_duration(self) -> int:
        """Calculate days from diagnosis to latest event"""
        if len(self.events) < 2:
            return 0
        
        try:
            diagnosis_dt = datetime.fromisoformat(self.diagnosis_date)
            latest_dt = datetime.fromisoformat(self.events[-1]["date"])
            return (latest_dt - diagnosis_dt).days
        except:
            return 0
    
    def get_event_summary(self) -> Dict:
        """Get summary of timeline events"""
        summary = {
            "total_events": len(self.events),
            "by_type": {},
            "by_severity": {},
            "timeline_span": self._calculate_duration()
        }
        
        for event in self.events:
            # Count by type
            event_type = event["event_type"]
            summary["by_type"][event_type] = summary["by_type"].get(event_type, 0) + 1
            
            # Count by severity
            severity = event["severity"]
            summary["by_severity"][severity] = summary["by_severity"].get(severity, 0) + 1
        
        return summary
    
    def to_json(self) -> str:
        """Export timeline to JSON"""
        return json.dumps(self.get_timeline(), indent=2)
    
    @staticmethod
    def from_json(json_data: str) -> "PatientTimeline":
        """Import timeline from JSON"""
        data = json.loads(json_data)
        timeline = PatientTimeline(data["patient_id"], data["diagnosis_date"])
        timeline.events = data["events"]
        return timeline


class TimelineVisualizationHelper:
    """Helper to format timeline data for visualization"""
    
    @staticmethod
    def format_for_display(timeline: PatientTimeline) -> Dict:
        """Format timeline for frontend display"""
        events = timeline.get_timeline()["events"]
        
        return {
            "patient_id": timeline.patient_id,
            "total_events": len(events),
            "timeline_items": [
                {
                    "id": e["event_id"],
                    "date": e["date"],
                    "title": e["title"],
                    "description": e["description"],
                    "type": e["event_type"],
                    "severity": e["severity"],
                    "icon": e["display_icon"],
                    "color": e["display_color"],
                    "details": e.get("additional_data", {})
                }
                for e in events
            ]
        }
    
    @staticmethod
    def create_sample_timeline() -> PatientTimeline:
        """Create a sample timeline for demonstration"""
        # Start with diagnosis 90 days ago
        diagnosis_date = (datetime.now() - timedelta(days=90)).isoformat()
        timeline = PatientTimeline("PATIENT-001", diagnosis_date)
        
        # Add sample events
        timeline.add_mutation_event(
            mutation_type="TP53",
            mutation_name="TP53 Loss of Function",
            confidence=0.95,
            date=(datetime.now() - timedelta(days=85)).isoformat()
        )
        
        timeline.add_treatment_event(
            treatment_type="Combination Therapy",
            dose="Medium",
            expected_efficacy=0.72,
            date=(datetime.now() - timedelta(days=80)).isoformat()
        )
        
        timeline.add_mutation_event(
            mutation_type="KRAS",
            mutation_name="KRAS G12V Activation",
            confidence=0.88,
            date=(datetime.now() - timedelta(days=60)).isoformat()
        )
        
        timeline.add_resistance_event(
            resistance_type="Drug Transporter Upregulation",
            resistance_score=0.68,
            affected_treatments=["Chemotherapy", "Targeted Therapy"],
            date=(datetime.now() - timedelta(days=40)).isoformat()
        )
        
        timeline.add_treatment_event(
            treatment_type="Immunotherapy - Checkpoint Inhibitor",
            dose="High",
            expected_efficacy=0.55,
            date=(datetime.now() - timedelta(days=30)).isoformat()
        )
        
        return timeline
