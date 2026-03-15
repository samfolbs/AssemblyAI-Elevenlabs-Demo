"""
Restaurant data including info, menu, and policies
"""


class RestaurantData:
    """Restaurant information and menu"""
    
    INFO = {
        "name": "Samfolbs Restaurant",
        "phone": "(01) 123-4567",
        "address": "12 Kingston Street, Lagos",
        "capacity": 50,
        "average_dining_time": 90,
        "deposit_required_party_size": 8,
        "cancellation_policy": "24 hours notice required",
        "tax_rate": 0.08,
        "hours": {
            "monday-thursday": {"open": "11:00", "close": "22:00"},
            "friday-saturday": {"open": "11:00", "close": "23:00"},
            "sunday": {"open": "12:00", "close": "21:00"}
        }
    }
    
    MENU = {
        "appetizers": [
            {
                "name": "Fried Pickles",
                "price": 10,
                "description": "Crispy dill pickle spears with ranch dipping sauce",
                "allergens": ["gluten"],
                "vegetarian": True,
                "spicy": False,
                "popular": True,
                "prep_time": 10
            },
            {
                "name": "Mozzarella Sticks",
                "price": 11,
                "description": "Breaded mozzarella with marinara sauce",
                "allergens": ["dairy", "gluten"],
                "vegetarian": True,
                "spicy": False,
                "popular": True,
                "prep_time": 12
            },
            {
                "name": "Buffalo Chicken Wings",
                "price": 14,
                "description": "Spicy wings with blue cheese dressing",
                "allergens": ["gluten"],
                "vegetarian": False,
                "spicy": True,
                "popular": True,
                "prep_time": 15
            },
            {
                "name": "Loaded Nachos",
                "price": 13,
                "description": "Tortilla chips with cheese, jalapeños, sour cream, and salsa",
                "allergens": ["dairy", "gluten"],
                "vegetarian": True,
                "spicy": True,
                "popular": True,
                "prep_time": 14
            },
            {
                "name": "Garlic Shrimp Skewers",
                "price": 15,
                "description": "Grilled shrimp skewers tossed in garlic butter",
                "allergens": ["shellfish", "dairy"],
                "vegetarian": False,
                "spicy": False,
                "popular": False,
                "prep_time": 12
            }
        ],
        "mains": [
            {
                "name": "Classic Cheeseburger",
                "price": 17,
                "description": "Angus beef, cheddar, lettuce, tomato, onion on brioche bun",
                "allergens": ["gluten", "dairy"],
                "vegetarian": False,
                "spicy": False,
                "popular": True,
                "prep_time": 18
            },
            {
                "name": "BBQ Ribs",
                "price": 26,
                "description": "Slow-cooked baby back ribs with house BBQ sauce",
                "allergens": [],
                "vegetarian": False,
                "spicy": False,
                "popular": True,
                "chef_special": True,
                "prep_time": 25
            },
            {
                "name": "Vegan Beyond Burger",
                "price": 19,
                "description": "Plant-based patty with vegan cheese and avocado",
                "allergens": ["gluten"],
                "vegetarian": True,
                "vegan": True,
                "prep_time": 15
            },
            {
                "name": "Grilled Salmon",
                "price": 24,
                "description": "Fresh grilled salmon with lemon butter sauce",
                "allergens": ["fish", "dairy"],
                "vegetarian": False,
                "spicy": False,
                "popular": True,
                "prep_time": 20
            },
            {
                "name": "Spicy Chicken Alfredo",
                "price": 21,
                "description": "Creamy alfredo pasta with grilled chicken and spice",
                "allergens": ["gluten", "dairy"],
                "vegetarian": False,
                "spicy": True,
                "popular": False,
                "prep_time": 22
            }
        ],
        "desserts": [
            {
                "name": "New York Cheesecake",
                "price": 9,
                "description": "Classic creamy cheesecake with berry compote",
                "allergens": ["dairy", "eggs", "gluten"],
                "vegetarian": True,
                "popular": True,
                "prep_time": 5
            },
            {
                "name": "Chocolate Lava Cake",
                "price": 10,
                "description": "Warm chocolate cake with molten center and vanilla ice cream",
                "allergens": ["dairy", "eggs", "gluten"],
                "vegetarian": True,
                "spicy": False,
                "popular": True,
                "prep_time": 8
            },
            {
                "name": "Apple Pie",
                "price": 8,
                "description": "Homemade apple pie with cinnamon and flaky crust",
                "allergens": ["gluten"],
                "vegetarian": True,
                "spicy": False,
                "prep_time": 6
            },
            {
                "name": "Tiramisu",
                "price": 11,
                "description": "Espresso-soaked ladyfingers with mascarpone cream",
                "allergens": ["dairy", "eggs", "gluten"],
                "vegetarian": True,
                "spicy": False,
                "popular": True,
                "prep_time": 6
            },
            {
                "name": "Vanilla Ice Cream Sundae",
                "price": 7,
                "description": "Vanilla ice cream with chocolate sauce and whipped cream",
                "allergens": ["dairy"],
                "vegetarian": True,
                "spicy": False,
                "popular": False,
                "prep_time": 4
            }
        ]
    }
    
    DAILY_SPECIALS = {
        "Monday": {
            "name": "Burger Monday",
            "description": "All burgers 20% off",
            "discount": "20%"
        },
        "Tuesday": {
            "name": "Taco Tuesday",
            "description": "$2 off all tacos",
            "discount": "$2"
        },
        "Wednesday": {
            "name": "Wine Wednesday",
            "description": "Half price wine bottles",
            "discount": "50%"
        },
        "Thursday": {
            "name": "Rib Night",
            "description": "BBQ Ribs special $22",
            "discount": "$4 off"
        },
        "Friday": {
            "name": "Fish Friday",
            "description": "Fresh catch of the day",
            "discount": "Market price"
        },
        "Saturday": {
            "name": "Prime Night",
            "description": "Premium steaks available",
            "discount": None
        },
        "Sunday": {
            "name": "Family Sunday",
            "description": "Kids eat free with adult entree",
            "discount": "Free"
        }
    }
    
    HAPPY_HOUR = {
        "time": "4-6 PM",
        "description": "Half price appetizers and $5 cocktails",
        "days": "Monday-Friday"
    }