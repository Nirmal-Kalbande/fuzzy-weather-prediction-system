async function predictWeather() {
  const temp = document.getElementById("temp").value;
  const hum = document.getElementById("hum").value;
  const wind = document.getElementById("wind").value;

  const resultDiv = document.getElementById("result");
  resultDiv.innerHTML = "⏳ Predicting weather...";

  try {
    const response = await fetch("http://127.0.0.1:5000/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ temp, hum, wind })
    });

    const data = await response.json();
    console.log("Server Response:", data);

    if (data.weather) {
      resultDiv.innerHTML = `🌦️ Predicted Weather: <b>${data.weather}</b>`;
    } else {
      resultDiv.innerHTML = `❌ Error: ${data.error}`;
    }
  } catch (error) {
    console.error("Error:", error);
    resultDiv.innerHTML =
      "❌ Something went wrong. Check the console for details.";
  }
}
