"""Geografik hisob-kitoblar: GPS nuqtalar orasidagi masofa."""

import math

EARTH_RADIUS_KM = 6371.0


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Ikki GPS nuqta orasidagi masofani kilometrda qaytaradi (Haversine formulasi).

    Yer shar shaklida deb olinadi, shuning uchun oddiy Pifagor teoremasidan aniqroq.
    """
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def bounding_box(lat: float, lon: float, radius_km: float) -> tuple[float, float, float, float]:
    """Nuqta atrofidagi "kvadrat" chegaralarini qaytaradi: (lat_min, lat_max, lon_min, lon_max).

    Bazadan buyurtmalarni olishda avval shu kvadrat bilan tez filtrlanadi,
    aniq masofa (haversine) esa faqat qolganlari uchun hisoblanadi.
    """
    d_lat = radius_km / 111.0  # 1 gradus kenglik ≈ 111 km
    d_lon = radius_km / (111.320 * math.cos(math.radians(lat)))
    return lat - d_lat, lat + d_lat, lon - d_lon, lon + d_lon




def nearest_within(
    lat: float, lon: float, points: list, radius_km: float, limit: int
) -> list[tuple[object, float]]:
    """Radius ichidagi nuqtalarni masofasi bilan, eng yaqinidan boshlab qaytaradi.

    points — "latitude" va "longitude" kalitlari bor istalgan yozuvlar (masalan, baza qatorlari).
    """
    result = []
    for point in points:
        distance = haversine(lat, lon, point["latitude"], point["longitude"])
        if distance <= radius_km:
            result.append((point, distance))
    result.sort(key=lambda pair: pair[1])
    return result[:limit]