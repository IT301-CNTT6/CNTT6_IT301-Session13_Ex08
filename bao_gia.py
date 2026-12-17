
class QuoteCache:
    # Khóa gồm quãng đường làm tròn 0,1 km và loại xe.
    def __init__(self, service):
        self._service = service
        self._cache = {}

    def quote(self, distance_km, vehicle):
        rounded_distance = round(distance_km, 1)
        key = (rounded_distance, vehicle)

        if key not in self._cache:
            self._cache[key] = self._service.price(
                rounded_distance, vehicle
            )

        return self._cache[key]

    def reset(self):
        self._cache.clear()

    def size(self):
        return len(self._cache)
