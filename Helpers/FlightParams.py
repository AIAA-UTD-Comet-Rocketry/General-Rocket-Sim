import math
from datetime import date, timedelta
import logging

from Helpers.IterationManager import IterationManager
from Helpers.MonteCarloManager import MonteCarloManager
from Helpers.LookupTable import LookupTable
from rocketpy import Environment
import json
from rocketpy.mathutils.function import Function
from rocketpy.motors import motor
import numpy as np
import pandas as pd
from Helpers.GetWeatherData import GetWeatherData

# HERE ARE THE VARIABLES YOU WILL HAVE TO CHANGE

Parameters = {}

Parameters["start_day"] = date.today()

Parameters["day"] = [Parameters["start_day"].year, Parameters["start_day"].month, Parameters["start_day"].day]
Parameters["hour"] = 14
Parameters["doing_monte_carlo"] = False


Parameters["has_bottail"] = False

Parameters["obtaining_motor_csv"] = True

Parameters["latitude"] = 31.043722
Parameters["longitude"] = -103.532806

# elevation was 750 meters
'''
url = f"https://openzenith.cyopsys.com/api/elevation?lat={Parameters['latitude']}&lon={Parameters['longitude']}"
response = requests.get(url, timeout=10)
print("URL:", response.url)
print("Status:", response.status_code)
print("Content-Type:", response.headers.get("Content-Type"))
print("Response:", repr(response.text[:1000]))

returnedData = response.json()

print(returnedData["elevation"])

Parameters["elevation"] = returnedData["elevation"]
'''
Parameters["elevation"] = 900

def calcKelvinfromFahrenheit(fTemp):
    return (fTemp - 32) * 5/9 + 273.15

Parameters["atmosphere_type"] = "custom_atmosphere"
Parameters["env_file"] = None

Parameters["base_pressure"] = 100440
Parameters["fahrenheit_temp"] = 90
Parameters["wind_u"] = 0
Parameters["wind_v"] = 0

# (year, month, day, hour)

Parameters["fetch_weather_data"] = False

Parameters["generated_files_location"] = "../Output/"


Parameters["motor_type"] = "liquid"

Parameters["motor_dry_mass"] = 14
Parameters["propellant_mass"] =  8.0869
Parameters["motor_thrust_file"] = "ShitfuckIrec2027Motor.eng"
Parameters["center_of_dry_mass_within_motor"] = 0.6
Parameters["burn_time"] = 4.985
Parameters["motor_length"] = 1.2192
Parameters["motor_position"] = 4.064 - Parameters["motor_length"] + 0.1
Parameters["nozzle_position"] = 1.1

#solid motor
Parameters["grain_inner_radius"] = .02
Parameters["grain_outer_radius"] = 0.098044196 / 2
Parameters["grain_height"] = 0.127
Parameters["nozzle_radius"] = 0.098 / 2
Parameters["throat_radius"] = .02286
Parameters["grain_center_of_mass_position"] = 0
Parameters["num_grains"] = 6
Parameters["grain_separation"] = .003175

#liquid motor
Parameters["oxidizer_liquid"] = "LOX"
Parameters["oxidizer_gas"] = "GOX"
Parameters["fuel_liquid"] = "Ethanol"
Parameters["fuel_gas"] = "Pressurant"

Parameters["oxidizer_liquid_density"] = 1141
Parameters["oxidizer_gas_density"] = 10
Parameters["fuel_liquid_density"] = 789
Parameters["fuel_gas_density"] = 10

Parameters["tank_radius"] = 0.06

OF = 1.3
ullage = 1.05
Parameters["oxidizer_mass"] = Parameters["propellant_mass"] * OF / (1 + OF)
Parameters["oxidizer_height"] = Parameters["oxidizer_mass"] / Parameters["oxidizer_liquid_density"] / (np.pi * Parameters["tank_radius"]**2) * ullage
Parameters["fuel_mass"] = Parameters["propellant_mass"] - Parameters["oxidizer_mass"]
Parameters["fuel_height"] = Parameters["fuel_mass"] / Parameters["fuel_liquid_density"] / (np.pi * Parameters["tank_radius"]**2) * ullage

Parameters["fuel_position"] = 0.25 + Parameters["fuel_height"] / 2
Parameters["oxidizer_position"] = 0.25 + Parameters["fuel_height"] + Parameters["oxidizer_height"] / 2

#rocket general
Parameters["rocket_mass"] = 14.953
Parameters["rocket_radius"] = 0.154686/2
Parameters["rocket_length"] = 3.08
Parameters["center_of_mass_without_motor"] = 2.09
Parameters["power_off_file"] = "2026IrecCdOff.csv"
Parameters["power_on_file"] = "2026IrecCdOn.csv"

#nose cone
Parameters["nose_cone_length"] = 0.813
Parameters["nose_cone_type"] = "von karman"

#fins
Parameters["fin_type"] = "lvhaack"
Parameters["fin_points"] = [[]]
Parameters["fin_position"] = 2.78
Parameters["fin_span"] = 0.216
Parameters["root_chord"] =0.279
Parameters["tip_chord"] = 0.091
Parameters["fin_cant_angle"] = 0
Parameters["fin_sweep_length"] = 0.173
Parameters["num_fins"] = 4


#bottail
if(Parameters["has_bottail"]):
    Parameters["bottail_pos"] = 0.813+0.152+0.305+0.508+0.864+0.152
    Parameters["bottail_bottom_radius"] = 0.129/2
    Parameters["bottail_length"] = 0.203

#rail buttons
Parameters["lower_railbutton_position"] = 3.01
Parameters["upper_railbutton_position"] = 3.01 - 0.952
Parameters["railbutton_angular_position"] = 150


#environment

#final rocket stuff
Parameters["inclination"] = 84
Parameters["heading"] = 270
Parameters["rail_length"] = 4.19

#airbrakes
Parameters["using_airbrakes"] = False

if(Parameters["using_airbrakes"]):
    Parameters["air_brake_drag"] = "../InputFiles/AirbrakeDrag.csv"
    Parameters["airbrake_sample_rate"] = 100 # 1 herz, so every .1 seconds
    Parameters["airbrake_clamp"] = True
    Parameters["override_rocket_drag"] = True
    Parameters["airbrake_area"] = 2 # in meters
    Parameters["airbrake_policy"] = LookupTable(Parameters["burn_time"])


Parameters["parachutes"] = {}

launchDate = [2025, 6, 12, 8]

# Iterate the loop to read the cell values
env = Environment(
    date=launchDate,
    latitude=Parameters["latitude"],
    longitude=Parameters["longitude"],
)

#env = Environment(latitude = FlightParams.envParams["latitude"], longitude = FlightParams.envParams["longitude"], elevation = FlightParams.envParams["elevation"])


Parameters["terminate_at_apogee"] = False

Parameters["use_openrocket"] = True



if Parameters["use_openrocket"]:
    print("Using Openrocket file for parameters! YOU MUST STILL FILL IN THfE FOLLOWING VARIABLES:\nVARIABLES START\n\n")
    with open("../InputFiles/RelevantOpenRocket.json", "r") as f:
        jsonData = json.load(f)
    for key in Parameters:
        # first do something like check if rail_position, if so get rail_id and from that do f"rail_{rail_id}_mass"
        # or something like that
        
        if key in jsonData:
            # print(f"Found {key} in the json, setting it now!")
            Parameters[key] = jsonData[key]
        else:
            print(f"{key},")
    print("\n\nVARIABLES END\n\n")
else:
    print("IMPORTANCE NOTICE! You are currently not importing a Openrocket file for your values, and thus are using those specified in FlightParams.py. Make sure every variable above this print is set accurately!")





Parameters["rocket_inertia_11"] = 10.8
Parameters["rocket_inertia_33"] = 0.60


Parameters["total_motor_mass"] = Parameters["motor_dry_mass"] + Parameters["propellant_mass"]
# area = pi * r^2 * height
Parameters["motor_volume"] = (((np.pi * Parameters["grain_outer_radius"] ** 2) - (np.pi * Parameters["grain_inner_radius"] ** 2)) * Parameters["motor_length"])
#Parameters["motor_inertia_11"] = (1/12)*Parameters["motor_dry_mass"]*(Parameters["grain_outer_radius"])**2
Parameters["motor_inertia_11"] = 0.6
Parameters["motor_density"] = Parameters["propellant_mass"]/Parameters["motor_volume"]
#Parameters["motor_inertia_33"] = ((1/4)*Parameters["motor_dry_mass"]*(Parameters["grain_outer_radius"])**2) + (1/12)*Parameters["motor_dry_mass"]*(Parameters["motor_length"])**2
Parameters["motor_inertia_33"] = 0.008

def load_eng(path):
    rows, header = [], None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(";"):
                continue
            if header is None:
                header = line.split()
                continue
            t, F = line.split()[:2]
            rows.append((float(t), float(F)))
    return header, np.array(rows)


header, curve = load_eng("../InputFiles/" + Parameters["motor_thrust_file"])  # or copy load_eng here
curve = curve[curve[:, 0] <= Parameters["burn_time"]]
_, idx = np.unique(curve[:, 0], return_index=True)
curve = curve[np.sort(idx)]
Parameters["thrust_curve"] = curve.tolist()
Parameters["impulse"] = float(np.trapezoid(curve[:, 1], curve[:, 0]))
print(f"Impulse is: {Parameters['impulse']}")

if(Parameters["atmosphere_type"] == "custom_atmosphere" and Parameters["fetch_weather_data"]):
    Parameters["pressure"], Parameters["fahrenheit_temp"], Parameters["wind_u"], Parameters["wind_v"] = GetWeatherData(Parameters["date"], Parameters["latitude"], Parameters["longitude"])

newTempArr = []
if isinstance(Parameters["fahrenheit_temp"], float) or isinstance(Parameters["fahrenheit_temp"], int):
    Parameters["temperature"] = calcKelvinfromFahrenheit(Parameters["fahrenheit_temp"])
else:
    for i in range(0, len(Parameters["fahrenheit_temp"]), 1):
        newTempArr.append((Parameters["fahrenheit_temp"][i][0], calcKelvinfromFahrenheit(Parameters["fahrenheit_temp"][i][1])))
    Parameters["temperature"] = newTempArr

if(not Parameters["fetch_weather_data"]):
    def temperature_function(height):
        L = 0.0065
        h0 = Parameters["elevation"]
        T0 = calcKelvinfromFahrenheit(Parameters["fahrenheit_temp"])

        return T0 - L * (height - h0)
    
    def pressure_function(height):
        h0 = Parameters["elevation"]
        p0 = Parameters["base_pressure"]
        g = 9.8
        M = 0.0289644
        R = 8.31446
        T = temperature_function(height)

        return p0 * math.exp((-g*M*(height - h0)) /(R*T))


    Parameters["pressure"] = pressure_function
    Parameters["temperature"] = temperature_function


Parameters["monte_carlo"] = MonteCarloManager(Parameters, Parameters["doing_monte_carlo"])


if(Parameters["doing_monte_carlo"]):
    Parameters["iterative_handler"] = IterationManager(Parameters["start_day"])
    Parameters["iterative_handler"].UpdateIterativeVariables(Parameters)