"""
Reservation management service
"""
import logging
from datetime import datetime
from typing import Dict, List, Optional
from models import Reservation
from config.restaurant_data import RestaurantData

logger = logging.getLogger(__name__)


class ReservationService:
    """Handle all reservation-related operations"""
    
    def __init__(self):
        self.reservations: List[Reservation] = []
        self.restaurant_info = RestaurantData.INFO
    
    def check_availability(self, date: str, time: str, party_size: int) -> Dict:
        """Check restaurant availability"""
        try:
            if not date or not time or not party_size:
                return {"available": False, "reason": "Missing information"}
            
            booking_datetime = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
            
            if booking_datetime < datetime.now():
                return {"available": False, "reason": "Cannot book in the past"}
            
            day_of_week = booking_datetime.strftime("%A").lower()
            
            hours = None
            for day_range, times in self.restaurant_info['hours'].items():
                if day_of_week in day_range:
                    hours = times
                    break
            
            if not hours:
                return {"available": False, "reason": "Closed on this day"}
            
            open_time = datetime.strptime(hours['open'], "%H:%M").time()
            close_time = datetime.strptime(hours['close'], "%H:%M").time()
            booking_time = booking_datetime.time()
            
            if not (open_time <= booking_time <= close_time):
                return {
                    "available": False, 
                    "reason": f"Outside hours. Open {hours['open']}-{hours['close']}"
                }
            
            existing = [r for r in self.reservations 
                       if r.date == date and r.time == time and r.status == "confirmed"]
            total_reserved = sum(r.party_size for r in existing)
            
            if total_reserved + party_size > self.restaurant_info['capacity']:
                return {"available": False, "reason": "Fully booked. Try different time?"}
            
            return {"available": True, "message": f"Available for {party_size} on {date} at {time}"}
            
        except Exception as e:
            logger.error(f"Availability check error: {e}")
            return {"available": False, "reason": "Error checking availability"}
    
    def create_reservation(self, booking_details: Dict, current_sentiment: str = "neutral") -> Reservation:
        """Create a new reservation"""
        try:
            reservation_id = f"RES{len(self.reservations)+1001}"
            
            reservation = Reservation(
                id=reservation_id,
                name=booking_details.get("name"),
                phone=booking_details.get("phone"),
                date=booking_details.get("date"),
                time=booking_details.get("time"),
                party_size=booking_details.get("party_size"),
                special_requests=booking_details.get("special_requests", ""),
                deposit_required=booking_details.get("party_size", 0) >= 
                                self.restaurant_info['deposit_required_party_size'],
                priority_handling=current_sentiment == "frustrated",
                notes="Customer expressed frustration" if current_sentiment == "frustrated" else ""
            )
            
            self.reservations.append(reservation)
            logger.info(f"Reservation created: {reservation_id}")
            
            return reservation
            
        except Exception as e:
            logger.error(f"Error creating reservation: {e}")
            raise
    
    def cancel_reservation(self, reservation_id: str = None, 
                          phone: str = None, reason: str = None) -> Dict:
        """Cancel an existing reservation"""
        try:
            reservation = self._find_reservation(reservation_id, phone)
            
            if not reservation:
                return {
                    "success": False,
                    "message": "No reservation found. Please check your confirmation number or phone number."
                }
            
            res_datetime = datetime.strptime(f"{reservation.date} {reservation.time}", 
                                           "%Y-%m-%d %H:%M")
            hours_until = (res_datetime - datetime.now()).total_seconds() / 3600
            
            if hours_until < 24:
                return {
                    "success": False,
                    "message": f"Your reservation is in {int(hours_until)} hours. "
                              f"Our policy requires 24 hours notice. "
                              f"Please call us at {self.restaurant_info['phone']}",
                    "requires_phone_call": True
                }
            
            reservation.status = 'cancelled'
            logger.info(f"Cancelled reservation {reservation.id}")
            
            return {
                "success": True,
                "message": f"Your reservation for {reservation.party_size} people "
                          f"on {reservation.date} at {reservation.time} has been cancelled.",
                "confirmation_number": reservation.id
            }
            
        except Exception as e:
            logger.error(f"Error cancelling reservation: {e}")
            return {"success": False, "message": "Error cancelling your reservation. Please try again."}
    
    def modify_reservation(self, reservation_id: str = None, phone: str = None, 
                          new_date: str = None, new_time: str = None, 
                          new_party_size: int = None) -> Dict:
        """Modify an existing reservation"""
        try:
            reservation = self._find_reservation(reservation_id, phone)
            
            if not reservation:
                return {"success": False, "message": "Reservation not found"}
            
            changes = []
            
            if new_date and new_date != reservation.date:
                check_time = new_time or reservation.time
                check_party_size = new_party_size or reservation.party_size
                
                availability = self.check_availability(new_date, check_time, check_party_size)
                if not availability.get('available'):
                    return {"success": False, "message": availability.get('reason')}
                
                reservation.date = new_date
                changes.append(f"date to {new_date}")
            
            if new_time and new_time != reservation.time:
                check_date = new_date or reservation.date
                check_party_size = new_party_size or reservation.party_size
                
                availability = self.check_availability(check_date, new_time, check_party_size)
                if not availability.get('available'):
                    return {"success": False, "message": availability.get('reason')}
                
                reservation.time = new_time
                changes.append(f"time to {new_time}")
            
            if new_party_size and new_party_size != reservation.party_size:
                reservation.party_size = new_party_size
                changes.append(f"party size to {new_party_size}")
            
            if not changes:
                return {"success": False, "message": "No changes specified"}
            
            logger.info(f"Modified reservation {reservation.id}: {', '.join(changes)}")
            
            return {
                "success": True,
                "message": f"Reservation updated! Changed {', '.join(changes)}.",
                "confirmation_number": reservation.id,
                "new_details": {
                    "date": reservation.date,
                    "time": reservation.time,
                    "party_size": reservation.party_size
                }
            }
            
        except Exception as e:
            logger.error(f"Error modifying reservation: {e}")
            return {"success": False, "message": "Error modifying reservation"}
    
    def lookup_reservation(self, reservation_id: str = None, phone: str = None, 
                          name: str = None, date: str = None) -> Dict:
        """Look up reservation details"""
        try:
            reservations = []
            
            if reservation_id:
                reservations = [r for r in self.reservations if r.id == reservation_id]
            elif phone:
                reservations = [r for r in self.reservations if r.phone == phone]
            elif name and date:
                reservations = [r for r in self.reservations 
                              if r.name.lower() == name.lower() and r.date == date]
            elif name:
                reservations = [r for r in self.reservations 
                              if r.name.lower() == name.lower()]
            
            if not reservations:
                return {"success": False, "message": "No reservations found"}
            
            confirmed = [r for r in reservations if r.status == 'confirmed']
            
            if not confirmed:
                return {"success": False, "message": "No active reservations found"}
            
            reservation = max(confirmed, key=lambda x: x.created_at)
            
            return {
                "success": True,
                "reservation": {
                    "confirmation_number": reservation.id,
                    "name": reservation.name,
                    "phone": reservation.phone,
                    "date": reservation.date,
                    "time": reservation.time,
                    "party_size": reservation.party_size,
                    "special_requests": reservation.special_requests or 'None',
                    "deposit_required": reservation.deposit_required
                }
            }
            
        except Exception as e:
            logger.error(f"Error looking up reservation: {e}")
            return {"success": False, "message": "Error looking up reservation"}
    
    def add_special_request(self, reservation_id: str, request_type: str, details: str) -> Dict:
        """Add special request to reservation"""
        try:
            reservation = self._find_reservation(reservation_id)
            
            if not reservation:
                return {"success": False, "message": "Reservation not found"}
            
            # Append to special requests
            if reservation.special_requests:
                reservation.special_requests += f" | {request_type}: {details}"
            else:
                reservation.special_requests = f"{request_type}: {details}"
            
            logger.info(f"Added {request_type} request to reservation {reservation_id}")
            
            return {
                "success": True,
                "message": f"Special request added: {details}",
                "confirmation_number": reservation_id
            }
            
        except Exception as e:
            logger.error(f"Error adding special request: {e}")
            return {"success": False, "message": "Error adding special request"}
    
    def get_wait_time(self, party_size: int, time: str = None) -> Dict:
        """Calculate estimated wait time"""
        try:
            current_hour = datetime.now().hour
            
            if 18 <= current_hour <= 20:
                base_wait = 45
                peak = True
            elif 12 <= current_hour <= 14:
                base_wait = 30
                peak = True
            else:
                base_wait = 15
                peak = False
            
            if party_size >= 6:
                base_wait += 20
            elif party_size >= 4:
                base_wait += 10
            
            now = datetime.now()
            current_time_str = now.strftime("%H:%M")
            upcoming_reservations = [
                r for r in self.reservations 
                if r.date == now.strftime("%Y-%m-%d") 
                and r.time >= current_time_str
                and r.status == 'confirmed'
            ]
            
            if len(upcoming_reservations) > 5:
                base_wait += 15
            
            return {
                "success": True,
                "wait_time_minutes": base_wait,
                "party_size": party_size,
                "is_peak_time": peak,
                "message": f"Current estimated wait time is {base_wait} minutes for a party of {party_size}.",
                "recommendation": "We recommend making a reservation for shorter wait times." if base_wait > 30 else None
            }
            
        except Exception as e:
            logger.error(f"Error calculating wait time: {e}")
            return {"success": False, "message": "Error calculating wait time"}
    
    def _find_reservation(self, reservation_id: str = None, 
                         phone: str = None) -> Optional[Reservation]:
        """Find a reservation by ID or phone"""
        if reservation_id:
            return next((r for r in self.reservations 
                        if r.id == reservation_id and r.status == 'confirmed'), None)
        elif phone:
            matching = [r for r in self.reservations 
                       if r.phone == phone and r.status == 'confirmed']
            if matching:
                return max(matching, key=lambda x: x.created_at)
        return None
    
    def get_statistics(self) -> Dict:
        """Get reservation statistics"""
        return {
            "total": len(self.reservations),
            "confirmed": len([r for r in self.reservations if r.status == "confirmed"]),
            "cancelled": len([r for r in self.reservations if r.status == "cancelled"])
        }