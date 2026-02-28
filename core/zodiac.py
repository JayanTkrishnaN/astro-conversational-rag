from datetime import datetime


def get_zodiac_sign(birth_date: str) -> str:
    try:
        date = datetime.strptime(birth_date, "%Y-%m-%d")
    except ValueError:
        return "Unknown"

    day = date.day
    month = date.month

    zodiac_ranges = [
        ("Aries", (3, 21), (4, 19)),
        ("Taurus", (4, 20), (5, 20)),
        ("Gemini", (5, 21), (6, 20)),
        ("Cancer", (6, 21), (7, 22)),
        ("Leo", (7, 23), (8, 22)),
        ("Virgo", (8, 23), (9, 22)),
        ("Libra", (9, 23), (10, 22)),
        ("Scorpio", (10, 23), (11, 21)),
        ("Sagittarius", (11, 22), (12, 21)),
        ("Capricorn", (12, 22), (1, 19)),  # Cross-year
        ("Aquarius", (1, 20), (2, 18)),
        ("Pisces", (2, 19), (3, 20)),
    ]

    for sign, start, end in zodiac_ranges:
        start_month, start_day = start
        end_month, end_day = end

        # Normal range
        if start_month < end_month:
            if (month == start_month and day >= start_day) or \
               (month == end_month and day <= end_day) or \
               (month > start_month and month < end_month):
                return sign

        # Cross-year range (Capricorn)
        else:
            if (month == start_month and day >= start_day) or \
               (month == end_month and day <= end_day):
                return sign

    return "Unknown"