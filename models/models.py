"""
Data models for Restaurant AI
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class Reservation:
    """Reservation model"""
    id: str
    name: str
    phone: str
    date: str
    time: str
    party_size: int
    special_requests: str = ""
    deposit_required: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    status: str = "confirmed"
    priority_handling: bool = False
    notes: str = ""
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "date": self.date,
            "time": self.time,
            "party_size": self.party_size,
            "special_requests": self.special_requests,
            "deposit_required": self.deposit_required,
            "created_at": self.created_at,
            "status": self.status,
            "priority_handling": self.priority_handling,
            "notes": self.notes
        }


@dataclass
class TakeoutOrder:
    """Takeout order model"""
    id: str
    name: str
    phone: str
    items: List[Dict]
    pickup_time: str
    total: float
    tax: float
    grand_total: float
    status: str = "received"
    expedited: bool = False
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "items": self.items,
            "pickup_time": self.pickup_time,
            "total": self.total,
            "tax": self.tax,
            "grand_total": self.grand_total,
            "status": self.status,
            "expedited": self.expedited
        }


@dataclass
class Customer:
    """Customer profile model"""
    name: str
    phone: str
    visit_count: int = 0
    total_spent: float = 0.0
    vip_status: bool = False
    preferences: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "name": self.name,
            "phone": self.phone,
            "visit_count": self.visit_count,
            "total_spent": self.total_spent,
            "vip_status": self.vip_status,
            "preferences": self.preferences
        }


@dataclass
class CallAnalytics:
    """Call analytics model"""
    total_calls: int = 0
    reservations_made: int = 0
    takeout_orders: int = 0
    cancelled_reservations: int = 0
    modified_reservations: int = 0
    avg_call_duration: float = 0.0
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "total_calls": self.total_calls,
            "reservations_made": self.reservations_made,
            "takeout_orders": self.takeout_orders,
            "cancelled_reservations": self.cancelled_reservations,
            "modified_reservations": self.modified_reservations,
            "avg_call_duration": self.avg_call_duration
        }