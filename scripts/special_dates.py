"""Shared local-calendar rules for developer and coffee celebrations."""
def is_programmer_day(local):
    return local.timetuple().tm_yday == 256

def is_coffee_day(local):
    return local.month == 10 and 1 <= local.day <= 3
