# Logitech Z407 Remote Control App (Windows Bluetooth Dial Replacement)

**Lost, broken, unresponsive, or battery-draining Logitech Z407 wireless Bluetooth control dial?**  
Control your **Logitech Z407 Bluetooth computer speakers with subwoofer** directly from your Windows PC over Bluetooth Low Energy (BLE) — no physical dial required.

> **¿Tu dial Bluetooth de Logitech Z407 no funciona, se perdió o se desconecta?**  
> Esta aplicación para Windows reemplaza el control inalámbrico original (Wireless Control Dial) directamente desde tu PC usando Bluetooth LE: volumen, **subir/bajar bass**, play/pausa y cambio de entrada (Bluetooth, Aux, USB).

---

## Why Use This App? (Logitech Z407 Dial Problems Solved)

Many Logitech Z407 owners run into issues with the wireless control puck/dial:
- Logitech Z407 Bluetooth dial **not working, unresponsive, blinking, or stuck**.
- **Lost or physically damaged** Z407 wireless control dial (which Logitech does not easily replace standalone).
- **Rapid AAA battery drain** on the wireless puck.
- Need to adjust **volume**, **bass level**, **play/pause**, or **input source (Bluetooth / AUX / USB)** right from your desktop.

This lightweight Windows app connects straight to the Z407 speakers' built-in BLE GATT service from your PC.

---

## Features

- **Volume Control (`Volume Up` / `Volume Down`):** Adjust speaker volume directly from Windows.
- **Bass Control (`Bass Up` / `Bass Down`):** Adjust subwoofer bass level up or down (added in this fork).
- **Play/Pause Control:** Play or pause audio playback.
- **Input Source Switching:** Switch seamlessly between **Bluetooth**, **Aux (3.5mm)**, and **USB** inputs.
- **Bluetooth Pairing:** Put the Z407 speakers into pairing mode for new devices.
- **Clean Two-Column UI & Custom Icon:** Volume controls stacked on the left, Bass controls stacked on the right, with a custom application icon.

---

## Download & Installation (Windows)

1. **Download the Latest Release:**
   - Go to the [Releases page](https://github.com/TMyoDev/Logitech-Z407-Remote-Control-App/releases/latest) and download the latest `.zip` archive (`Z407-Remote-v1.1.0-win64.zip`).
2. **Extract the ZIP File:**
   - Right-click the downloaded `.zip` file and choose **Extract All...**.
3. **Run the Application:**
   - Open the extracted folder and double-click **`Z407 Remote.exe`**.

---

## Usage

1. **Disconnect the Physical Dial (If You Still Have It):**
   - Remove the AAA batteries from the original Logitech Z407 wireless dial so it does not hold the single BLE slot.
2. **Connect to Your Speakers:**
   - Open `Z407 Remote.exe` and click **Connect**. Wait a few seconds for the Bluetooth LE scan and handshake to complete.
3. **Control Your Speakers:**
   - Use **Play/Pause**, **Volume Up / Down**, **Bass Up / Down**, the input dropdown (**Bluetooth / Aux / USB**), or **Pairing**.

---

## Important Notes & Troubleshooting

- **Single BLE Connection Limit:** Logitech Z407 speakers only allow **one Bluetooth Low Energy control connection** at a time. If your physical dial is nearby with batteries in it, the app will not be able to control the speakers until you remove the dial's batteries.
- **Bluetooth Required on PC:** Your Windows PC needs built-in Bluetooth or an inexpensive USB Bluetooth 4.0+ (BLE) dongle.
- **Windows SmartScreen Warning:** Because the `.exe` is unsigned, Windows Defender SmartScreen may prompt on first launch; click *More info → Run anyway*, or inspect and build the Python source yourself below.

---

## Run or Build from Source

Requires **Python 3.12+** on Windows:

```bash
pip install -r requirements.txt
python main.py
```

To compile `Z407 Remote.exe` with `cx_Freeze`:

```bash
python setup.py build
```

---

## Credits & Acknowledgements

- **Original Application:** Created by [Georgi724/Logitech-Z407-Remote-Control-App](https://github.com/Georgi724/Logitech-Z407-Remote-Control-App). This repository is an updated fork with reconstructed Python source code, **Bass Up / Bass Down** controls, reordered layout, and a custom icon.
- **Z407 BLE Protocol:** Community reverse-engineering of the Logitech Z407 Bluetooth Low Energy GATT commands (including bass `8000`/`8001` and volume/input codes).
