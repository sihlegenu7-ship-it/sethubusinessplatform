"""Utility functions for Sethu's Studio backend."""

import random
import string
from datetime import datetime


def generate_appointment_reference() -> str:
    """
    Generate a unique appointment reference in format: APPT-YYYYMMDD-XXXX
    
    Where XXXX is 4 random alphanumeric characters for uniqueness.
    Example: APPT-20261011-A7K2
    """
    today = datetime.now().strftime("%Y%m%d")
    random_suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"APPT-{today}-{random_suffix}"
