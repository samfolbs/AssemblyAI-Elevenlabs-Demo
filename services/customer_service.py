"""
Customer management service
"""
import logging
from typing import Dict, Optional
from models import Customer

logger = logging.getLogger(__name__)


class CustomerService:
    """Handle customer profile operations"""
    
    def __init__(self):
        self.customers: Dict[str, Customer] = {}
    
    def recognize_customer(self, phone: str) -> Optional[Customer]:
        """Recognize customer by phone number"""
        return self.customers.get(phone)
    
    def update_customer_profile(self, customer_data: Dict) -> Optional[Customer]:
        """Update or create customer profile"""
        try:
            phone = customer_data.get('phone')
            if not phone:
                return None
            
            if phone not in self.customers:
                self.customers[phone] = Customer(
                    name=customer_data.get("name"),
                    phone=phone
                )
            
            customer = self.customers[phone]
            customer.visit_count += 1
            
            # Update VIP status
            if customer.visit_count >= 5:
                customer.vip_status = True
            
            logger.info(f"Updated profile for: {customer.name} (Visits: {customer.visit_count})")
            
            return customer
            
        except Exception as e:
            logger.error(f"Error updating customer profile: {e}")
            return None
    
    def get_customer_by_phone(self, phone: str) -> Optional[Customer]:
        """Get customer by phone number"""
        return self.customers.get(phone)
    
    def get_all_vip_customers(self) -> list:
        """Get all VIP customers"""
        return [c for c in self.customers.values() if c.vip_status]
    
    def get_statistics(self) -> Dict:
        """Get customer statistics"""
        return {
            "total_customers": len(self.customers),
            "vip_customers": len(self.get_all_vip_customers()),
            "average_visits": sum(c.visit_count for c in self.customers.values()) / len(self.customers) if self.customers else 0
        }