from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import random
import time

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://verdant-palmier-c1ce5e.netlify.app/"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base environmental values
device_ids = ["ECOTRACE-001", "ECOTRACE-002", "ECOTRACE-003"]
temperature = {d: 25.0 for d in device_ids}
humidity = {d: 55.0 for d in device_ids}
gas = {d: 500 for d in device_ids}
battery_levels = {d: 100.0 for d in device_ids}
signal_strengths = {d: 100.0 for d in device_ids}
boot_time = time.time()

# Nairobi coordinates
base_lat = -1.2921
base_lon = 36.8219

class Telemetry(BaseModel):
    device_id: str
    timestamp: float
    temperature: float | None
    humidity: float | None
    gas: int | None
    co2: int | None
    latitude: float | None
    longitude: float | None
    aqi: int | None
    battery: int | None
    signal: int | None
    uptime: int
    status: str
    device_health: str
    online: bool

@app.get("/telemetry")
def get_all_telemetry():
    devices_data = []

    for device_id in device_ids:
        # Randomly decide if online (~96% online)
        is_online = random.random() >= 0.04

        if is_online:
            # Smooth variation
            temperature[device_id] += random.uniform(-0.2, 0.25)
            humidity[device_id] += random.uniform(-0.4, 0.4)
            gas[device_id] += random.randint(-4, 8)

            # Clamp values
            temp_clamped = max(18, min(temperature[device_id], 38))
            hum_clamped = max(25, min(humidity[device_id], 90))
            gas_clamped = max(300, min(gas[device_id], 2000))

            co2 = int(gas_clamped * 1.6)
            aqi = int((gas_clamped - 300) / 1700 * 500)
            aqi = max(0, min(aqi, 500))

            lat = base_lat + random.uniform(-0.002, 0.002)
            lon = base_lon + random.uniform(-0.002, 0.002)

            battery_levels[device_id] -= random.uniform(0.02, 0.08)
            if battery_levels[device_id] < 40 and random.random() < 0.1:
                battery_levels[device_id] += random.uniform(0.5, 2)
            battery_levels[device_id] = max(0, min(battery_levels[device_id], 100))

            signal_strengths[device_id] += random.uniform(-2, 2)
            signal_strengths[device_id] = max(5, min(signal_strengths[device_id], 100))

            # Status & health
            if gas_clamped > 1500:
                status = "critical"
            elif gas_clamped > 1000:
                status = "warning"
            else:
                status = "normal"

            if battery_levels[device_id] < 20 or aqi > 300:
                health = "failing"
            elif signal_strengths[device_id] < 30:
                health = "degraded"
            else:
                health = "good"

            devices_data.append(Telemetry(
                device_id=device_id,
                timestamp=time.time(),
                temperature=round(temp_clamped,2),
                humidity=round(hum_clamped,2),
                gas=gas_clamped,
                co2=co2,
                latitude=lat,
                longitude=lon,
                aqi=aqi,
                battery=int(battery_levels[device_id]),
                signal=int(signal_strengths[device_id]),
                uptime=int(time.time() - boot_time),
                status=status,
                device_health=health,
                online=True
            ))
        else:
            # Offline device
            devices_data.append(Telemetry(
                device_id=device_id,
                timestamp=time.time(),
                temperature=None,
                humidity=None,
                gas=None,
                co2=None,
                latitude=None,
                longitude=None,
                aqi=None,
                battery=None,
                signal=None,
                uptime=int(time.time() - boot_time),
                status="offline",
                device_health="unknown",
                online=False
            ))

    return devices_data