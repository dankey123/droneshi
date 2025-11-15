const int voltagePin = A0;   // Solar panel positive terminal
const int shuntPin = A1;     // After shunt resistor
const float shuntResistor = 330.0; // in ohms
const float referenceVoltage = 5.0; // Adjust if using 3.3V Arduino

void setup() {
  Serial.begin(9600);
}

void loop() {
  int rawVpanel = analogRead(voltagePin);
  int rawVshunt = analogRead(shuntPin);

  float vPanel = rawVpanel * (referenceVoltage / 1023.0);
  float vShunt = rawVshunt * (referenceVoltage / 1023.0);

  float current = (vPanel - vShunt) / shuntResistor; // in Amperes
  

  Serial.print("Solar Voltage: ");
  Serial.print(vPanel, 3);
  Serial.print(" V | Current: ");
  Serial.print(current * 1000.0, 3); // Convert to milliamps
  Serial.print(" mA| " );
  Serial.print("power: ");
  Serial.print(current*1000*vPanel);
  Serial.println(" milliwatts");

  delay(500);
}
