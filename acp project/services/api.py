import requests

def get_fuel_price(location):
    # Placeholder for external fuel price API integration
    # Return dummy data for now
    # Current Pakistani petrol price: ₨400 per liter
    return {
        "status": "success",
        "location": location,
        "price_per_liter": 400,
        "currency": "PKR"
    }
