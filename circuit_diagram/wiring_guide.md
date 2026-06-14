# Circuit Diagram — ESP32 IoT Vehicle Tracker
## Wiring Reference (No Hardware? Use Wokwi.com to simulate)

```
                    ┌──────────────────────────────────┐
                    │            ESP32 DevKit            │
                    │                                    │
   NEO-6M GPS       │  3.3V ──────────────── VCC (GPS)  │
   ┌──────────┐     │  GND  ──────────────── GND (GPS)  │
   │ VCC      │─────│  3.3V                              │
   │ GND      │─────│  GND                               │
   │ TX (GPS) │─────│  GPIO 16 (RX2)  ← GPS data in     │
   │ RX (GPS) │─────│  GPIO 17 (TX2)  → GPS config out  │
   └──────────┘     │                                    │
                    │                                    │
   Relay Module     │  GPIO 25 ───── IN (Relay)          │
   ┌──────────┐     │  5V     ───── VCC (Relay)          │
   │ IN       │─────│  GND    ───── GND (Relay)          │
   │ VCC      │─────│                                    │
   │ GND      │─────│                                    │
   │ COM      │──── Vehicle ignition positive wire       │
   │ NO       │──── Ignition switch output               │
   └──────────┘                                          │
                    │                                    │
   Active Buzzer    │  GPIO 26 ──[330Ω]── Buzzer (+)    │
   ┌──────────┐     │  GND    ────────── Buzzer (-)     │
   │  +       │─────│                                    │
   │  -       │─────│                                    │
   └──────────┘     │                                    │
                    │                                    │
   LED (Status)     │  GPIO 27 ──[220Ω]── LED (+)       │
   ┌──────────┐     │  GND    ────────── LED (-)        │
   │  Anode   │─────│                                    │
   │  Cathode │─────│                                    │
   └──────────┘     └──────────────────────────────────┘

   Power Supply: 5V via USB (simulation) or 12V car battery → 5V buck converter
```

## Pin Summary Table

| Component         | ESP32 Pin | Connection       | Notes                     |
|-------------------|-----------|------------------|---------------------------|
| GPS TX            | GPIO 16   | UART2 RX         | Receive location data     |
| GPS RX            | GPIO 17   | UART2 TX         | Send config commands      |
| GPS VCC           | 3.3V      | Power            | Do NOT use 5V             |
| GPS GND           | GND       | Ground           |                           |
| Relay IN          | GPIO 25   | Control signal   | HIGH=ON, LOW=OFF          |
| Relay VCC         | 5V        | Power            | Needs 5V for relay coil   |
| Relay COM         | —         | Car ignition (+) | Vehicle wire              |
| Relay NO          | —         | Ignition output  | Normally Open contact     |
| Buzzer (+)        | GPIO 26   | Via 330Ω         | Active buzzer             |
| Buzzer (-)        | GND       | Ground           |                           |
| LED Anode         | GPIO 27   | Via 220Ω         | Status indicator          |
| LED Cathode       | GND       | Ground           |                           |

## Online Simulation (No Hardware Required)
1. Go to https://wokwi.com
2. Click "New Project" → "ESP32"
3. Add components: ESP32 + GPS (NEO-6M) + LED + Buzzer
4. Paste the arduino_code/vehicle_tracker.ino code
5. Click Play ▶ to simulate

## Tinkercad Simulation
1. Go to https://www.tinkercad.com
2. Create New Circuit
3. Search for "Arduino Uno" (closest to ESP32 for basic simulation)
4. Add GPS, LED, Buzzer components
5. Wire as per diagram above
