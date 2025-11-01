#include <SoftwareSerial.h>

SoftwareSerial BTSerial(10, 11);
const int VRx = A0;
const int VRy = A1;
const int SW  = 2;
const int ANALOG_CENTER = 512;
const int DEADZONE = 20;

void setup() {
  Serial.begin(9600);
  BTSerial.begin(9600);
  pinMode(VRx, INPUT);
  pinMode(VRy, INPUT);
  pinMode(SW, INPUT_PULLUP);
  delay(50);
}

int applyDeadzoneAndMap(int raw) {
  int offset = raw - ANALOG_CENTER;
  if (abs(offset) <= DEADZONE) return 0;
  return map(offset, -ANALOG_CENTER, ANALOG_CENTER, -1023, 1023);
}

void loop() {
  int rawX = analogRead(VRx);
  int rawY = analogRead(VRy);
  int btn = digitalRead(SW);
  int x = applyDeadzoneAndMap(rawX);
  int y = applyDeadzoneAndMap(rawY);
  int buttonPressed = (btn == LOW) ? 1 : 0;

  BTSerial.print(x);
  BTSerial.print(",");
  BTSerial.print(y);
  BTSerial.print(",");
  BTSerial.println(buttonPressed);

  Serial.print("X="); Serial.print(x);
  Serial.print(" Y="); Serial.print(y);
  Serial.print(" Btn="); Serial.println(buttonPressed);

  delay(20);
}
