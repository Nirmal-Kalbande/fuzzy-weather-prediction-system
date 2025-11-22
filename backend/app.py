from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

app = Flask(__name__)
CORS(app)

# Fuzzy Input Variables
temperature = ctrl.Antecedent(np.arange(0, 51, 1), 'temperature')
humidity = ctrl.Antecedent(np.arange(0, 101, 1), 'humidity')
wind = ctrl.Antecedent(np.arange(0, 51, 1), 'wind')

# Fuzzy Output Variable
weather = ctrl.Consequent(np.arange(0, 101, 1), 'weather')

# Membership Functions
temperature['cold'] = fuzz.trimf(temperature.universe, [0, 0, 20])
temperature['warm'] = fuzz.trimf(temperature.universe, [15, 25, 35])
temperature['hot'] = fuzz.trimf(temperature.universe, [30, 50, 50])

humidity['low'] = fuzz.trimf(humidity.universe, [0, 0, 40])
humidity['medium'] = fuzz.trimf(humidity.universe, [30, 50, 70])
humidity['high'] = fuzz.trimf(humidity.universe, [60, 100, 100])

wind['calm'] = fuzz.trimf(wind.universe, [0, 0, 15])
wind['breezy'] = fuzz.trimf(wind.universe, [10, 25, 40])
wind['windy'] = fuzz.trimf(wind.universe, [30, 50, 50])

weather['bad'] = fuzz.trimf(weather.universe, [0, 0, 40])
weather['average'] = fuzz.trimf(weather.universe, [30, 50, 70])
weather['good'] = fuzz.trimf(weather.universe, [60, 100, 100])

# Fuzzy Rules
rule1 = ctrl.Rule(temperature['cold'] & humidity['high'], weather['bad'])
rule2 = ctrl.Rule(temperature['warm'] & humidity['medium'], weather['average'])
rule3 = ctrl.Rule(temperature['hot'] & humidity['low'], weather['good'])
rule4 = ctrl.Rule(wind['windy'], weather['bad'])
rule5 = ctrl.Rule(wind['calm'] & humidity['low'], weather['good'])

# Additional rules for full coverage
rule6 = ctrl.Rule(temperature['hot'] & humidity['medium'], weather['average'])
rule7 = ctrl.Rule(temperature['warm'] & humidity['high'], weather['bad'])
rule8 = ctrl.Rule(wind['breezy'] & humidity['medium'], weather['average'])

weather_ctrl = ctrl.ControlSystem([
    rule1, rule2, rule3, rule4, rule5,
    rule6, rule7, rule8
])

weather_sim = ctrl.ControlSystemSimulation(weather_ctrl)


@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        print("Received:", data)

        t = float(data['temp'])
        h = float(data['hum'])
        w = float(data['wind'])

        # Give inputs to fuzzy system
        weather_sim.input['temperature'] = t
        weather_sim.input['humidity'] = h
        weather_sim.input['wind'] = w

        # Process (Inference + Defuzzification)
        weather_sim.compute()

        # Safe handling of missing fuzzy output
        if 'weather' not in weather_sim.output:
            fuzzy_value = 50  # fallback = average weather
        else:
            fuzzy_value = weather_sim.output['weather']

        # Convert to readable prediction
        if fuzzy_value < 35:
            result = "🌧️ Bad Weather"
        elif fuzzy_value < 70:
            result = "⛅ Average Weather"
        else:
            result = "☀️ Good Weather"

        return jsonify({"weather": result})

    except Exception as e:
        print("Backend Error:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
