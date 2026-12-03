// ---- Constants: names for pins and settings ----
const int PIN_ADC = A1;       // heart signal input
const int PIN_LED_GREEN = 7;  // D7, active-low
const int PIN_LED_RED = 8;    // D8, active-low
const int SAMPLE_PERIOD_US = 2000;
const int SAMPLES_PER_SEC = 500;
const int LOW_LIMIT = 500;
const int HIGH_LIMIT = 15800;
const int HOLD_RED_LIGHT = SAMPLES_PER_SEC / 2;
unsigned long last_sample_time = 0;
int sample_count = 0;
int red_hold_count = 0;

void setup() {
  // 1. Start USB serial
  Serial.begin(230400);                         //bits per second - need ~500 * 6 * 10
  unsigned long start = millis();               // time since power-on, in ms
  while (!Serial && millis() - start < 3000) {  // wait for the PC, at most 3 s
  }

  // 2. ADC: 14 - bit
  analogReadResolution(14);

  // 3. LEDs: outputs, both OFF
  pinMode(PIN_LED_GREEN, OUTPUT);
  pinMode(PIN_LED_RED, OUTPUT);
  digitalWrite(PIN_LED_GREEN, HIGH);  // HIGH = off (active-low)
  digitalWrite(PIN_LED_RED, HIGH);
  last_sample_time = micros();
}

void loop() {
  // put your main code here, to run repeatedly:
  unsigned long sample_time = micros();
  if (sample_time - last_sample_time >= SAMPLE_PERIOD_US) {  //2 ms
    last_sample_time = last_sample_time + SAMPLE_PERIOD_US;
    int data = analogRead(PIN_ADC);

    if (data < LOW_LIMIT || data > HIGH_LIMIT) {  //lower than 0.1V || bigger than 3.2V
      red_hold_count = HOLD_RED_LIGHT;
    } else if (counter > 0) {
      red_hold_count--;
    }

    if (red_hold_count > 0) {
      digitalWrite(PIN_LED_RED, LOW);  //red on

    } else {
      digitalWrite(PIN_LED_RED, HIGH);  //red off
    }

    Serial.println(data);  //send it over the USB
    sample_count = sample_count + 1;

    if (sample_count >= SAMPLES_PER_SEC) {  // 1 sec
      sample_count = 0;
      digitalWrite(PIN_LED_GREEN, !digitalRead(PIN_LED_GREEN));  // toggle
    }
  }
}
