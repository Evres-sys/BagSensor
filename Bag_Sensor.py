
import RPi.GPIO as GPIO
import time
import subprocess
import base64
import openai

# Define GPIO pins
TRIG = 13       # GPIO pin for Trig of Ultrasonic Sensor
ECHO = 15        # GPIO pin for Echo of Ultrasonic Sensor
BtnPin = 33     # GPIO pin for Button Input
VIBRATION_MOTOR = 16  # GPIO pin for Vibration Motor

def setup():
    """ Setup the GPIO pins for the ultrasonic sensor and vibration motor """
    GPIO.setmode(GPIO.BOARD)

	# Setup for ultrasonic sensor
    GPIO.setup(TRIG, GPIO.OUT)
    GPIO.setup(ECHO, GPIO.IN)

    # Setup for vibration motor
    GPIO.setup(VIBRATION_MOTOR, GPIO.OUT)
    GPIO.output(VIBRATION_MOTOR, GPIO.LOW)  # Turn off the vibration motor initially
    
    # Set BtnPin's mode is input, and pull up to high level(3.3V)
    GPIO.setup(BtnPin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.add_event_detect(BtnPin, GPIO.BOTH, callback=detect, bouncetime=200)

# Set OpenAI Key
openai.api_key = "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"

# Define image filename
image_path = 'captured_image.jpg'

# Encode to Base54 function
def encode_image(image_path):
    with open(image_path, 'rb') as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def distance():
    """ Measure the distance using the ultrasonic sensor """
    GPIO.output(TRIG, 0)
    time.sleep(0.000002)
    GPIO.output(TRIG, 1)
    time.sleep(0.00001)
    GPIO.output(TRIG, 0)

    while GPIO.input(ECHO) == 0:
        pass
    time1 = time.time()
    
    while GPIO.input(ECHO) == 1:
        pass
    time2 = time.time()

    duration = time2 - time1
    return (duration * 340 / 2) * 100  # Convert to centimeters

def vibrate_for_seconds(seconds=0.5):
    """ Activate the vibration motor for a specified number of seconds """
    GPIO.output(VIBRATION_MOTOR, GPIO.HIGH)  # Turn on the vibration motor
    time.sleep(seconds)  # Keep it on for the specified duration
    GPIO.output(VIBRATION_MOTOR, GPIO.LOW)  # Turn off the vibration motor
	

# OpenAI API TTS
def RunOpenAI(x):
	if x == 1:
		# Capture the image using fswebcam
		subprocess.run(['fswebcam', '-r', '1280x720', '--no-banner', image_path])
		
		# Encode the image to Base64
		base64_image = encode_image(image_path)
		
		# Create the payload for the API request
		messages = [
			{
				"role": "user",
				"content": [
					{"type": "text", "text": "List the nearest obstacles (5 max) within 5 meters, starting from closest to furthest. Prioritize obstacles above waist level. Be concise, keep within 20 words."},
					{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
				],
			}
		]
		
		# Send the request to OpenAI's API
		response = openai.chat.completions.create(
			model="gpt-4o-mini",
			messages=messages,
			max_tokens=300,
		)
		
		# Output result
		print(response.choices[0].message.content) # Prints result to console
		subprocess.run(["espeak", response.choices[0].message.content]) # Text-To-Speech Implementation to connected speakers

def detect(chn):
	RunOpenAI(GPIO.input(BtnPin))

def loop():
    """ Main loop that checks the distance and controls the vibration motor """
    while True: # Vibration Buzzer main loop
        dis = distance()
        print(f"Object detected at: {dis} cm")

        if 300 < dis < 600: # Far distance
            vibrate_for_seconds(0.1)
        elif 50 < dis <= 300: # Nearby distance
            vibrate_for_seconds(0.3)
        elif dis <= 50: # Close distance
            vibrate_for_seconds(1.5)
            
        time.sleep(0.3)

def destroy():
    GPIO.cleanup()

if __name__ == "__main__":
	setup()
	subprocess.run(["espeak", "POWER ON"])
	try:
		loop()
	except KeyboardInterrupt:
		destroy()