#include <EEPROM.h>

void setup() {
  Serial.begin(9600);
  delay(1000);

  int addr = 0;
  float voltage, current;
  int i = 0;

  while (addr + 8 <= EEPROM.length()) {
    EEPROM.get(addr, voltage);
    addr += sizeof(float);

    EEPROM.get(addr, current);
    addr += sizeof(float);

    if (voltage == 0.0 && current == 0.0) continue;

    Serial.print("Reading ");
    Serial.print(i++);
    Serial.print(": Voltage = ");
    Serial.print(voltage, 3);
    Serial.print(" V | Current = ");
    Serial.print(current * 1000.0, 3);
    Serial.print(" mA | Power = ");
    Serial.print(voltage * current * 1000.0, 2);
    Serial.println(" mW");
  }
}

void loop() {}

