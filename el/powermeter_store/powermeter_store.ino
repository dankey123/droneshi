#include <EEPROM.h>

const int voltagePin = A0;
const int shuntPin = A1;
const float shuntResistor = 330.0;  // Consider lowering this
const float referenceVoltage = 5.0;

int addr = 0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int rawVpanel = analogRead(voltagePin);
  int rawVshunt = analogRead(shuntPin);

  float vPanel = rawVpanel * (referenceVoltage / 1023.0);
  float vShunt = rawVshunt * (referenceVoltage / 1023.0);
  float current = (vPanel - vShunt) / shuntResistor;

  // Store if there's space
  if (addr + 8 <= EEPROM.length()) {
    EEPROM.put(addr, vPanel);
    addr += sizeof(float);

    EEPROM.put(addr, current);
    addr += sizeof(float);


  } else {
    Serial.println("EEPROM full!");
  }

  delay(1000);  // 1 reading per second
}

