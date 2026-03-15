"""
Takeout order management service
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List
from models import TakeoutOrder
from config.restaurant_data import RestaurantData

logger = logging.getLogger(__name__)


class OrderService:
    """Handle all takeout order operations"""
    
    def __init__(self):
        self.orders: List[TakeoutOrder] = []
        self.menu = RestaurantData.MENU
        self.tax_rate = RestaurantData.INFO['tax_rate']
    
    def create_order(self, order_details: Dict, current_sentiment: str = "neutral") -> TakeoutOrder:
        """Create a takeout order"""
        try:
            order_id = f"TO{len(self.orders)+2001}"
            total = 0
            items_details = []
            prep_time = 0
            
            for item_name in order_details.get("items", []):
                for category in self.menu.values():
                    for item in category:
                        if item_name.lower() in item["name"].lower():
                            total += item["price"]
                            prep_time = max(prep_time, item.get("prep_time", 15))
                            items_details.append({
                                "name": item["name"],
                                "price": item["price"]
                            })
                            break
            
            if not items_details:
                raise ValueError("No valid items found")
            
            # Expedite if customer is frustrated
            if current_sentiment == "frustrated":
                prep_time = max(prep_time - 5, 10)
            
            est_ready = datetime.now() + timedelta(minutes=prep_time+10)
            tax = round(total * self.tax_rate, 2)
            grand_total = round(total + tax, 2)
            
            order = TakeoutOrder(
                id=order_id,
                name=order_details.get("name"),
                phone=order_details.get("phone"),
                items=items_details,
                pickup_time=est_ready.strftime("%I:%M %p"),
                total=total,
                tax=tax,
                grand_total=grand_total,
                expedited=current_sentiment == "frustrated"
            )
            
            self.orders.append(order)
            logger.info(f"Takeout order created: {order_id}")
            
            return order
            
        except Exception as e:
            logger.error(f"Error creating order: {e}")
            raise
    
    def check_order_status(self, order_id: str = None, phone: str = None) -> Dict:
        """Check takeout order status"""
        try:
            order = None
            
            if order_id:
                order = next((o for o in self.orders if o.id == order_id), None)
            elif phone:
                matching = [o for o in self.orders if o.phone == phone]
                if matching:
                    # Get most recent order
                    order = matching[-1]
            
            if not order:
                return {"success": False, "message": "Order not found"}
            
            return {
                "success": True,
                "order_id": order.id,
                "status": order.status,
                "pickup_time": order.pickup_time,
                "items": [item['name'] for item in order.items],
                "total": order.grand_total,
                "message": f"Your order will be ready at {order.pickup_time}"
            }
            
        except Exception as e:
            logger.error(f"Error checking order status: {e}")
            return {"success": False, "message": "Error checking order status"}
    
    def calculate_bill(self, items: List[str], tip_percentage: float = 0) -> Dict:
        """Calculate total bill for menu items"""
        try:
            subtotal = 0
            found_items = []
            not_found = []
            
            for item_name in items:
                found = False
                for category, menu_items in self.menu.items():
                    for item in menu_items:
                        if item_name.lower() in item['name'].lower():
                            subtotal += item['price']
                            found_items.append({
                                "name": item['name'],
                                "price": item['price']
                            })
                            found = True
                            break
                    if found:
                        break
                
                if not found:
                    not_found.append(item_name)
            
            if not found_items:
                return {"success": False, "message": "None of the items were found on our menu"}
            
            tax = round(subtotal * self.tax_rate, 2)
            tip = round(subtotal * (tip_percentage / 100), 2) if tip_percentage > 0 else 0
            total = round(subtotal + tax + tip, 2)
            
            return {
                "success": True,
                "items": found_items,
                "subtotal": subtotal,
                "tax": tax,
                "tax_rate": f"{self.tax_rate * 100}%",
                "tip": tip,
                "tip_percentage": f"{tip_percentage}%" if tip_percentage > 0 else "No tip",
                "total": total,
                "not_found": not_found if not_found else None
            }
            
        except Exception as e:
            logger.error(f"Error calculating bill: {e}")
            return {"success": False, "message": "Error calculating bill"}
    
    def get_item_details(self, item_name: str) -> Dict:
        """Get detailed information about a menu item"""
        try:
            for category, items in self.menu.items():
                for item in items:
                    if item_name.lower() in item['name'].lower():
                        return {
                            "success": True,
                            "item": {
                                "name": item['name'],
                                "price": item['price'],
                                "description": item['description'],
                                "category": category,
                                "allergens": item.get('allergens', []),
                                "vegetarian": item.get('vegetarian', False),
                                "vegan": item.get('vegan', False),
                                "spicy": item.get('spicy', False),
                                "popular": item.get('popular', False),
                                "prep_time": item.get('prep_time', 15)
                            }
                        }
            
            return {"success": False, "message": f"'{item_name}' not found on menu"}
            
        except Exception as e:
            logger.error(f"Error getting item details: {e}")
            return {"success": False, "message": "Error retrieving item details"}
    
    def get_daily_specials(self, meal_time: str = "all") -> Dict:
        """Get daily specials"""
        try:
            day_of_week = datetime.now().strftime("%A")
            today_special = RestaurantData.DAILY_SPECIALS.get(
                day_of_week,
                {"name": "Chef's Special", "description": "Ask your server"}
            )
            
            happy_hour = RestaurantData.HAPPY_HOUR if meal_time in ["happy_hour", "all"] else None
            
            return {
                "success": True,
                "today": day_of_week,
                "daily_special": today_special,
                "happy_hour": happy_hour
            }
            
        except Exception as e:
            logger.error(f"Error getting specials: {e}")
            return {"success": False, "message": "Error retrieving specials"}
    
    def search_menu(self, query: str = None, vegetarian: bool = None, 
                   vegan: bool = None, no_spicy: bool = None, 
                   popular_only: bool = None, exclude_allergens: List[str] = None) -> Dict:
        """Search menu items based on criteria"""
        try:
            results = []
            
            for category, items in self.menu.items():
                for item in items:
                    # Apply filters
                    if vegetarian and not item.get("vegetarian"):
                        continue
                    if vegan and not item.get("vegan"):
                        continue
                    if no_spicy and item.get("spicy"):
                        continue
                    if popular_only and not item.get("popular"):
                        continue
                    if exclude_allergens:
                        if any(allergen in item.get("allergens", []) for allergen in exclude_allergens):
                            continue
                    if query and query.lower() not in item["name"].lower() and query.lower() not in item["description"].lower():
                        continue
                    
                    results.append({
                        "name": item["name"],
                        "price": item["price"],
                        "description": item["description"],
                        "category": category
                    })
            
            return {
                "success": True,
                "results": results,
                "count": len(results)
            }
            
        except Exception as e:
            logger.error(f"Error searching menu: {e}")
            return {"success": False, "message": "Error searching menu"}
    
    def get_statistics(self) -> Dict:
        """Get order statistics"""
        return {
            "total": len(self.orders),
            "active": len([o for o in self.orders if o.status != "completed"])
        }