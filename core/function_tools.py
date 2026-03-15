"""
OpenAI function tools definitions
"""


FUNCTION_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_reservation",
            "description": "Create a restaurant reservation after confirming all details with the customer",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Customer's full name"},
                    "phone": {"type": "string", "description": "Customer's phone number"},
                    "date": {"type": "string", "description": "Reservation date in YYYY-MM-DD format"},
                    "time": {"type": "string", "description": "Reservation time in HH:MM format (24-hour)"},
                    "party_size": {"type": "integer", "description": "Number of people"},
                    "special_requests": {"type": "string", "description": "Any special requests or occasions"}
                },
                "required": ["name", "phone", "date", "time", "party_size"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_menu",
            "description": "Search menu items based on dietary restrictions or preferences",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term for menu items"},
                    "vegetarian": {"type": "boolean", "description": "Filter for vegetarian items"},
                    "vegan": {"type": "boolean", "description": "Filter for vegan items"},
                    "no_spicy": {"type": "boolean", "description": "Exclude spicy items"},
                    "popular_only": {"type": "boolean", "description": "Show only popular items"},
                    "exclude_allergens": {"type": "array", "items": {"type": "string"}, "description": "Allergens to exclude"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_takeout_order",
            "description": "Create a takeout order after confirming items and customer details",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Customer's name"},
                    "phone": {"type": "string", "description": "Customer's phone number"},
                    "items": {"type": "array", "items": {"type": "string"}, "description": "List of menu items ordered"}
                },
                "required": ["name", "phone", "items"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": "Check if restaurant has availability for a specific date, time, and party size",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
                    "time": {"type": "string", "description": "Time in HH:MM format"},
                    "party_size": {"type": "integer", "description": "Number of people"}
                },
                "required": ["date", "time", "party_size"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_reservation",
            "description": "Cancel an existing reservation using confirmation number or phone number",
            "parameters": {
                "type": "object",
                "properties": {
                    "reservation_id": {"type": "string", "description": "Reservation confirmation number (e.g., RES1001)"},
                    "phone": {"type": "string", "description": "Customer's phone number if they don't have confirmation number"},
                    "reason": {"type": "string", "description": "Optional cancellation reason"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "modify_reservation",
            "description": "Change the date, time, or party size of an existing reservation",
            "parameters": {
                "type": "object",
                "properties": {
                    "reservation_id": {"type": "string", "description": "Reservation ID to modify"},
                    "phone": {"type": "string", "description": "Phone number for lookup if no ID provided"},
                    "new_date": {"type": "string", "description": "New date in YYYY-MM-DD format"},
                    "new_time": {"type": "string", "description": "New time in HH:MM format"},
                    "new_party_size": {"type": "integer", "description": "New number of people"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_reservation",
            "description": "Look up details of an existing reservation",
            "parameters": {
                "type": "object",
                "properties": {
                    "reservation_id": {"type": "string"},
                    "phone": {"type": "string"},
                    "name": {"type": "string"},
                    "date": {"type": "string", "description": "Date to search in YYYY-MM-DD"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_wait_time",
            "description": "Get estimated wait time for walk-in customers",
            "parameters": {
                "type": "object",
                "properties": {
                    "party_size": {"type": "integer", "description": "Number of people"},
                    "time": {"type": "string", "description": "Desired arrival time"}
                },
                "required": ["party_size"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_bill",
            "description": "Calculate total cost for menu items with tax and optional tip",
            "parameters": {
                "type": "object",
                "properties": {
                    "items": {"type": "array", "items": {"type": "string"}, "description": "List of menu item names"},
                    "tip_percentage": {"type": "number", "description": "Tip percentage (e.g., 15, 18, 20)"}
                },
                "required": ["items"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_item_details",
            "description": "Get detailed information about a specific menu item including ingredients and allergens",
            "parameters": {
                "type": "object",
                "properties": {
                    "item_name": {"type": "string", "description": "Name of the menu item"}
                },
                "required": ["item_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_daily_specials",
            "description": "Get today's specials, happy hour deals, or current promotions",
            "parameters": {
                "type": "object",
                "properties": {
                    "meal_time": {
                        "type": "string",
                        "enum": ["lunch", "dinner", "happy_hour", "all"],
                        "description": "Which meal period to check"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_special_request",
            "description": "Add special requests, dietary restrictions, or accommodations to a reservation",
            "parameters": {
                "type": "object",
                "properties": {
                    "reservation_id": {"type": "string"},
                    "request_type": {
                        "type": "string",
                        "enum": ["dietary", "allergy", "seating", "celebration", "accessibility", "other"]
                    },
                    "details": {"type": "string", "description": "Description of the special request"}
                },
                "required": ["reservation_id", "request_type", "details"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_order_status",
            "description": "Check the status and estimated ready time of a takeout order",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "Takeout order ID"},
                    "phone": {"type": "string", "description": "Phone number if order ID unknown"}
                }
            }
        }
    }
]