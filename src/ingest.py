import requests

url = "https://archive-api.open-meteo.com/v1/archive"
response = requests.get(url, params = {"latitude": 52.37, "longitude": 4.90, "start_date": "2023-01-01", "end_date": "2023-01-31", "hourly": "temperature_2m"
                            })

print(response.status_code)
data = response.json()
print(data["hourly"]["temperature_2m"])