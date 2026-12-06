
import sys
import requests

# Import the PyQt5 components used to build the application window
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout
)

# Import Qt alignment options
from PyQt5.QtCore import Qt


# Create the WeatherApp class
# QWidget is the parent class that provides the application window
class WeatherApp(QWidget):

    # Constructor: automatically executes when WeatherApp() is created
    def __init__(self):
        super().__init__()

        # Create the widgets (elements displayed in the application)
        self.city_label = QLabel("Enter city name: ", self)
        self.city_input = QLineEdit(self)
        self.get_weather_button = QPushButton("Get Weather", self)
        self.temperature_label = QLabel(self)
        self.emoji_label = QLabel(self)
        self.description_label = QLabel(self)

        # Call the function that sets up the interface
        self.initUI()

    # Set up the application's user interface
    def initUI(self):

        # Set the title displayed at the top of the window
        self.setWindowTitle("Weather App")

        # Create a vertical layout to organize widgets from top to bottom
        vbox = QVBoxLayout()

        # Add widgets to the vertical layout
        vbox.addWidget(self.city_label)
        vbox.addWidget(self.city_input)
        vbox.addWidget(self.get_weather_button)
        vbox.addWidget(self.temperature_label)
        vbox.addWidget(self.emoji_label)
        vbox.addWidget(self.description_label)

        # Apply the layout to the application window
        self.setLayout(vbox)

        # Center the text inside the widgets
        self.city_label.setAlignment(Qt.AlignCenter)
        self.city_input.setAlignment(Qt.AlignCenter)
        self.emoji_label.setAlignment(Qt.AlignCenter)
        self.temperature_label.setAlignment(Qt.AlignCenter)
        self.description_label.setAlignment(Qt.AlignCenter)

        # Assign object names so CSS can target individual widgets
        self.city_label.setObjectName("city_label")
        self.city_input.setObjectName("city_input")
        self.get_weather_button.setObjectName("get_weather_button")
        self.temperature_label.setObjectName("temperature_label")
        self.emoji_label.setObjectName("emoji_label")
        self.description_label.setObjectName("description_label")


        # Style the application using Qt Style Sheets (similar to CSS)
        self.setObjectName("WeatherApp")
        self.setAttribute(Qt.WA_StyledBackground, True)


        self.setStyleSheet("""
            QWidget#WeatherApp {
                background-color: qlineargradient(
                    x1: 0, y1: 0,
                    x2: 1, y2: 1,
                    stop: 0 #141E30,
                    stop: 1 #243B55
                );
            }
            QLabel, QPushButton {
                font-family: calibri;
            }

            QLabel#city_label {
                font-size: 40px;
                font-style: italic;
            }

            QLineEdit#city_input {
                font-size: 40px;
                min-height: 55px;
                min-width: 300px;
                padding: 8px;
            }

            QPushButton#get_weather_button {
                font-size: 30px;
                font-weight: bold;
            }

            QLabel#temperature_label {
                font-size: 75px;
            }

            QLabel#emoji_label {
                font-size: 100px;
                font-family: "Apple Color Emoji";
            }

            QLabel#description_label {
                font-size: 50px;
            }
        """)

        # Connect the button's clicked event to the get_weather function
        # Clicking the button executes get_weather()
        self.get_weather_button.clicked.connect(self.get_weather)

    # Retrieve weather information from the API
    def get_weather(self):

        # OpenWeatherMap API key
        api_key = "b53d07d07d4d3881bcf9b77d0bd6d2f7"

        # Retrieve the text entered by the user
        location = self.city_input.text()

        # Separate the location into city, state, and country
        try:
            city, state, country = location.split(", ")

        # Handle cases where the user does not enter all three values
        except ValueError:
            self.display_error("Enter city, state, country")
            return

        # Build the API URL using the user's location and API key
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city},{state},{country}&appid={api_key}"

        try:
            # Send a GET request to the API
            response = requests.get(url)

            # Check whether the request returned an HTTP error
            response.raise_for_status()

            # Convert the JSON response into a Python dictionary
            data = response.json()

            # Check whether the API returned a successful response
            if data["cod"] == 200:
                self.display_weather(data)

        # Handle HTTP errors such as invalid API keys or missing cities
        except requests.exceptions.HTTPError as http_error:

            # Check the HTTP status code to determine the error
            match response.status_code:

                case 400:
                    self.display_error("Bad request:\nPlease check your input")

                case 401:
                    self.display_error("Unauthorized:\nInvalid API key")

                case 403:
                    self.display_error("Forbidden:\nAccess is denied")

                case 404:
                    self.display_error("Not found:\nCity not found")

                case 500:
                    self.display_error("Internal Server Error:\nPlease try again later")

                case 502:
                    self.display_error("Bad Gateway:\nInvalid response from the server")

                case 503:
                    self.display_error("Service Unavailable:\nServer is down")

                case 504:
                    self.display_error("Gateway Timeout:\nNo response from the server")

                # Handle any other HTTP errors
                case _:
                    self.display_error(f"HTTP error occurred:\n{http_error}")

        # Handle problems connecting to the internet
        except requests.exceptions.ConnectionError:
            self.display_error("Connection Error:\nCheck your internet connection")

        # Handle requests that take too long
        except requests.exceptions.Timeout:
            self.display_error("Timeout Error:\nThe request timed out")

        # Handle too many redirects
        except requests.exceptions.TooManyRedirects:
            self.display_error("Too many Redirects:\nCheck the URL")

        # Handle other request-related errors
        except requests.exceptions.RequestException as req_error:
            self.display_error(f"Request Error:\n{req_error}")

    # Display an error message inside the application
    def display_error(self, message):

        # Change the font size so the error message fits
        self.temperature_label.setStyleSheet("font-size: 30px;")

        # Display the error message
        self.temperature_label.setText(message)

        # Clear the previous weather emoji and description
        self.emoji_label.clear()
        self.description_label.clear()

    # Display the weather information received from the API
    def display_weather(self, data):

        # Reset the temperature font size
        self.temperature_label.setStyleSheet("font-size: 75px;")

        # Retrieve the temperature in Kelvin from the API response
        temperature_k = data["main"]["temp"]

        # Convert Kelvin to Fahrenheit and round to one decimal place
        temperature_f = round((temperature_k * 9/5) - 459.67, 1)

        # Retrieve the weather condition ID and description
        weather_id = data["weather"][0]["id"]
        weather_description = data["weather"][0]["description"]

        # Display the temperature, emoji, and weather description
        self.temperature_label.setText(f"{temperature_f:.0f}℉")
        self.emoji_label.setText(self.get_weather_emoji(weather_id))
        self.description_label.setText(weather_description)

    # Static method: determines which emoji matches the weather condition
    # Does not need self because it doesn't use any instance attributes
    @staticmethod
    def get_weather_emoji(weather_id):

        # Thunderstorms
        if 200 <= weather_id <= 232:
            return "⛈️"

        # Drizzle
        elif 300 <= weather_id <= 321:
            return "⛅️"

        # Rain
        elif 500 <= weather_id <= 531:
            return "🌧️"

        # Snow
        elif 600 <= weather_id <= 622:
            return "❄️"

        # Atmosphere conditions such as fog and mist
        elif 701 <= weather_id <= 741:
            return "🌫️"

        # Volcanic ash
        elif weather_id == 762:
            return "🌋"

        # Squalls
        elif weather_id == 771:
            return "💨"

        # Tornado
        elif weather_id == 781:
            return "🌪️"

        # Clear sky
        elif weather_id == 800:
            return "☀️"

        # Clouds
        elif 801 <= weather_id <= 804:
            return "☁️"

        # Return an empty string if no condition matches
        else:
            return ""


# Entry point: this code runs when the Python file is executed directly
if __name__ == "__main__":

    # Create the PyQt application
    app = QApplication(sys.argv)

    # Create an instance of the WeatherApp class
    # This automatically executes __init__()
    weather_app = WeatherApp()

    # Display the application window
    weather_app.show()

    # Start the application's event loop
    # Keeps the window responsive until the user closes it
    sys.exit(app.exec_())
