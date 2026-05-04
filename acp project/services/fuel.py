# Placeholder for fuel analytics logic

def calculate_fuel_consumption(distance, avg_consumption_per_100km):
    """
    Calculate estimated fuel needed for a distance.
    """
    if not distance or not avg_consumption_per_100km:
        return 0
    return (distance / 100) * avg_consumption_per_100km
