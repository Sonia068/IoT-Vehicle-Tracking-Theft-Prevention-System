/*
 * ============================================================
 *  IoT Vehicle Tracking & Theft Prevention System
 *  ESP32 Firmware — Arduino IDE
 * ============================================================
 *
 *  Hardware connections:
 *  ─────────────────────
 *  NEO-6M GPS   TX  → ESP32 GPIO 16 (RX2)
 *               RX  → ESP32 GPIO 17 (TX2)
 *               VCC → 3.3 V
 *               GND → GND
 *
 *  Relay Module IN   → GPIO 25
 *              VCC   → 5 V
 *              GND   → GND
 *
 *  Buzzer            → GPIO 26
 *  LED (status)      → GPIO 27
 *
 *  Libraries required (install via Arduino Library Manager):
 *    - TinyGPSPlus   by Mikal Hart
 *    - PubSubClient  by Nick O'Leary
 *    - WiFi          (built-in ESP32 core)
 *
 * ============================================================
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <TinyGPSPlus.h>

// ── Wi-Fi credentials ────────────────────────────────────────
const char* WIFI_SSID     = "Your_WiFi_SSID";
const char* WIFI_PASSWORD = "Your_WiFi_Password";

// ── MQTT broker (free public broker for testing) ─────────────
const char* MQTT_SERVER   = "broker.hivemq.com";
const int   MQTT_PORT     = 1883;
const char* MQTT_CLIENT_ID = "ESP32_VehicleNode_001";

// ── MQTT topics ───────────────────────────────────────────────
const char* TOPIC_GPS     = "vehicle/gps";        // publish GPS data
const char* TOPIC_STATUS  = "vehicle/status";     // publish engine status
const char* TOPIC_CONTROL = "vehicle/control";    // subscribe: LOCK / UNLOCK
const char* TOPIC_ALERT   = "vehicle/alert";      // publish theft alerts

// ── Pin definitions ───────────────────────────────────────────
#define GPS_RX_PIN   16    // GPS TX  → ESP32 RX2
#define GPS_TX_PIN   17    // GPS RX  → ESP32 TX2
#define RELAY_PIN    25    // Relay control (HIGH = engine ON)
#define BUZZER_PIN   26    // Active buzzer
#define LED_PIN      27    // Status LED

// ── Geofence centre (set to your home / depot location) ───────
const double GEO_CENTER_LAT =  28.6139;   // Connaught Place, New Delhi
const double GEO_CENTER_LON =  77.2090;
const double GEO_RADIUS_M   = 500.0;      // 500 metres

// ── Objects ───────────────────────────────────────────────────
HardwareSerial gpsSerial(2);   // UART2
TinyGPSPlus    gps;
WiFiClient     wifiClient;
PubSubClient   mqttClient(wifiClient);

// ── State ─────────────────────────────────────────────────────
bool engineLocked        = false;
bool lastInsideGeofence  = true;
unsigned long lastPublish = 0;
const unsigned long PUBLISH_INTERVAL_MS = 5000;   // publish every 5 s

// ═══════════════════════════════════════════════════════════════
//  Setup
// ═══════════════════════════════════════════════════════════════
void setup() {
    Serial.begin(115200);
    gpsSerial.begin(9600, SERIAL_8N1, GPS_RX_PIN, GPS_TX_PIN);

    pinMode(RELAY_PIN,  OUTPUT);
    pinMode(BUZZER_PIN, OUTPUT);
    pinMode(LED_PIN,    OUTPUT);

    // Engine ON by default
    digitalWrite(RELAY_PIN,  HIGH);
    digitalWrite(BUZZER_PIN, LOW);
    digitalWrite(LED_PIN,    HIGH);

    connectWiFi();

    mqttClient.setServer(MQTT_SERVER, MQTT_PORT);
    mqttClient.setCallback(onMQTTMessage);
    engineLocked = true;

    Serial.println("[BOOT] Vehicle Tracker ready.");
}

// ═══════════════════════════════════════════════════════════════
//  Main loop
// ═══════════════════════════════════════════════════════════════
void loop() {
    // Feed GPS characters to the TinyGPS parser
    // while (gpsSerial.available()) {
    //     gps.encode(gpsSerial.read());
    // }


    // Keep MQTT alive
    if (!mqttClient.connected()) reconnectMQTT();
    mqttClient.loop();

    // Publish every PUBLISH_INTERVAL_MS
    if (millis() - lastPublish >= PUBLISH_INTERVAL_MS) {
        lastPublish = millis();

        // if (gps.location.isValid()) {
        //     publishGPS();
        //     checkGeofence();
        // } else {
        //     Serial.println("[GPS] Waiting for fix …");
        //     blinkLED(3);
        // }

        publishGPS();
        checkGeofence();
    }
}

// ═══════════════════════════════════════════════════════════════
//  GPS publish
// ═══════════════════════════════════════════════════════════════
void publishGPS() {
    // double lat   = gps.location.lat();
    // double lon   = gps.location.lng();
    // double speed = gps.speed.kmph();
    // double alt   = gps.altitude.meters();
    // uint32_t sats = gps.satellites.value();


    double lat   = 28.6139;
    double lon   = 77.2090;
    double speed = 35.0;
    double alt   = 210.0;
    uint32_t sats = 8;

    // Build JSON payload
    char payload[256];
    snprintf(payload, sizeof(payload),
        "{\"lat\":%.6f,\"lon\":%.6f,\"speed\":%.2f,"
        "\"alt\":%.1f,\"sats\":%u,\"locked\":%s}",
        lat, lon, speed, alt, sats,
        engineLocked ? "true" : "false"
    );

    mqttClient.publish(TOPIC_GPS, payload);
    Serial.printf("[GPS] Lat=%.6f  Lon=%.6f  Speed=%.1f km/h\n", lat, lon, speed);
}

// ═══════════════════════════════════════════════════════════════
//  Geofence check
// ═══════════════════════════════════════════════════════════════
void checkGeofence() {
    // double lat = gps.location.lat();
    // double lon = gps.location.lng();
    double lat = 28.6139;
    double lon = 77.2090;
    double dist = distanceMetres(GEO_CENTER_LAT, GEO_CENTER_LON, lat, lon);
    bool inside  = dist <= GEO_RADIUS_M;

    if (!inside && lastInsideGeofence) {
        // Vehicle just exited the geofence
        Serial.println("[ALERT] Vehicle exited geofence!");
        mqttClient.publish(TOPIC_ALERT, "GEOFENCE_EXIT");
        triggerBuzzer(2);
    }

    // Theft logic: outside + engine supposedly locked
    // if (!inside && engineLocked && gps.speed.kmph() > 5.0) {
     if (!inside && engineLocked && 35.0 > 5.0) {
        Serial.println("[THEFT] Unauthorised movement detected!");
        mqttClient.publish(TOPIC_ALERT, "THEFT_DETECTED");
        triggerBuzzer(5);
    }

    lastInsideGeofence = inside;
}

// ═══════════════════════════════════════════════════════════════
//  MQTT callback — handles LOCK / UNLOCK commands
// ═══════════════════════════════════════════════════════════════
void onMQTTMessage(char* topic, byte* payload, unsigned int length) {
    String msg = "";
    for (unsigned int i = 0; i < length; i++) {
        msg += (char)payload[i];
    }
    msg.trim();

    Serial.printf("[MQTT] Received on %s: %s\n", topic, msg.c_str());

    if (msg == "LOCK") {
        engineLocked = true;
        digitalWrite(RELAY_PIN,  LOW);    // Cut ignition
        digitalWrite(LED_PIN,    LOW);
        mqttClient.publish(TOPIC_STATUS, "{\"engine\":\"LOCKED\"}");
        Serial.println("[CONTROL] Engine LOCKED.");
    }
    else if (msg == "UNLOCK") {
        engineLocked = false;
        digitalWrite(RELAY_PIN,  HIGH);   // Restore ignition
        digitalWrite(LED_PIN,    HIGH);
        mqttClient.publish(TOPIC_STATUS, "{\"engine\":\"UNLOCKED\"}");
        Serial.println("[CONTROL] Engine UNLOCKED.");
    }
}

// ═══════════════════════════════════════════════════════════════
//  Network helpers
// ═══════════════════════════════════════════════════════════════
void connectWiFi() {
    Serial.printf("[WiFi] Connecting to %s …", WIFI_SSID);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }
    Serial.printf("\n[WiFi] Connected. IP: %s\n",
                  WiFi.localIP().toString().c_str());
}

void reconnectMQTT() {
    while (!mqttClient.connected()) {
        Serial.printf("[MQTT] Connecting to %s …", MQTT_SERVER);
        if (mqttClient.connect(MQTT_CLIENT_ID)) {
            Serial.println(" connected.");
            mqttClient.subscribe(TOPIC_CONTROL);
        } else {
            Serial.printf(" failed (state=%d). Retrying in 3 s\n",
                          mqttClient.state());
            delay(3000);
        }
    }
}

// ═══════════════════════════════════════════════════════════════
//  Utility helpers
// ═══════════════════════════════════════════════════════════════

// Haversine formula — returns distance in metres
double distanceMetres(double lat1, double lon1, double lat2, double lon2) {
    const double R = 6371000.0;  // Earth radius in metres
    double dLat    = radians(lat2 - lat1);
    double dLon    = radians(lon2 - lon1);
    double a       = sin(dLat / 2) * sin(dLat / 2) +
                     cos(radians(lat1)) * cos(radians(lat2)) *
                     sin(dLon / 2) * sin(dLon / 2);
    return R * 2 * atan2(sqrt(a), sqrt(1 - a));
}

void triggerBuzzer(int beeps) {
    for (int i = 0; i < beeps; i++) {
        digitalWrite(BUZZER_PIN, HIGH);
        delay(200);
        digitalWrite(BUZZER_PIN, LOW);
        delay(150);
    }
}

void blinkLED(int times) {
    for (int i = 0; i < times; i++) {
        digitalWrite(LED_PIN, HIGH); delay(150);
        digitalWrite(LED_PIN, LOW);  delay(150);
    }
}
