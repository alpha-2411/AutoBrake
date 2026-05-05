#include "BluetoothSerial.h"
BluetoothSerial SerialBT;

// Ultrasonic Pins
#define TRIG 5
#define ECHO 18

// Motor Driver Pins
#define IN1 26
#define IN2 27
#define ENA 14   // PWM

long duration;
int distance;
int speedValue;

void setup() {
  Serial.begin(115200);
  SerialBT.begin("Smart Brake System");

  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);

  pinMode(IN1, OUTPUT);

  // Motor Forward
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
}

void loop() {

  // Ultrasonic Distance Read
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);

  duration = pulseIn(ECHO, HIGH);
  distance = duration * 0.034 / 2;

  // Speed Control Logic
  if (distance > 50) {
    speedValue = 255;   // Full Speed
  }
  else if (distance > 30) {
    speedValue = 180;
  }
  else if (distance > 20) {
    speedValue = 120;
  }
  else if (distance > 10) {
    speedValue = 80;
  }
  else {
    speedValue = 0;     // Brake
  }

  analogWrite(ENA, speedValue);

  // Serial Monitor
  Serial.print("Distance: ");
  Serial.print(distance);
  Serial.print(" cm | Speed: ");
  Serial.println(speedValue);

  // Bluetooth Terminal Output
  SerialBT.print("Distance: ");
  SerialBT.print(distance);
  SerialBT.print(" cm | Speed: ");
  SerialBT.println(speedValue);

  delay(200);
}