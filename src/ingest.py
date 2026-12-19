import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def create_session() -> requests.Session:
    """Create an HTTP session with a retry policy."""

    retry_policy = Retry(
        total=3,
        connect=3,
        read=3,
        status=3,
        other=0,
        backoff_factor=1,
        backoff_jitter=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
    )

    adapter = HTTPAdapter(max_retries=retry_policy)

    session = requests.Session()
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session

def fetch_weather_data(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
) -> dict:
    """Fetch historical hourly weather data from Open-Meteo."""

    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": "temperature_2m",
    }

    with create_session() as session:
        response = session.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()

if __name__ == "__main__":
    weather_data = fetch_weather_data(
        latitude=52.37,
        longitude=4.90,
        start_date="2023-01-01",
        end_date="2023-01-31",
    )

    print(weather_data)