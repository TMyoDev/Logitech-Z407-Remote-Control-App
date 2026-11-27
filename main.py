import asyncio
import os
import sys
from threading import Thread
from tkinter import messagebox

import customtkinter as ctk
from bleak import BleakClient, BleakGATTCharacteristic, BleakScanner

SERVICE_UUID = "0000fdc2-0000-1000-8000-00805f9b34fb"
COMMAND_UUID = "c2e758b9-0e78-41e0-b0cb-98a593193fc5"
RESPONSE_UUID = "b84ac9c6-29c5-46d4-bba1-9d534784330f"


def get_resource_path(filename: str) -> str:
    """Resolve resource path for both source runs and frozen builds."""
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, filename)


class AsyncBleakScanner(BleakScanner):
    _device_queue: asyncio.Queue

    def __init__(self, **kwargs):
        super().__init__(self._device_found, **kwargs)
        self._device_queue = asyncio.Queue()

    async def _device_found(self, device, advertisement_data):
        await self._device_queue.put(device)

    async def async_discover(self, timeout=5):
        discovered_devices = set()
        await self.start()
        try:
            async with asyncio.timeout(timeout):
                while True:
                    device = await self._device_queue.get()
                    if device.address not in discovered_devices:
                        discovered_devices.add(device.address)
                        yield device
        except TimeoutError:
            pass
        await self.stop()


class Z407Remote:
    def __init__(self, address: str):
        self.address = address
        self.client = BleakClient(address)
        self.connected = False

    async def connect(self):
        await self.client.connect()
        await self.client.start_notify(RESPONSE_UUID, self._receive_data)
        await self._send_command("8405")

    async def disconnect(self):
        await self.client.disconnect()
        self.connected = False

    async def __aenter__(self):
        await self.connect()

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.disconnect()

    async def _receive_data(self, sender: BleakGATTCharacteristic, data: bytearray):
        print(bytes(data))
        if data == b"\xd4\x05\x01":
            await self._send_command("8400")
        elif data == b"\xd4\x00\x01":
            self.connected = True

    async def _send_command(self, command: str):
        await self.client.write_gatt_char(
            COMMAND_UUID, bytes.fromhex(command), response=False
        )

    async def volume_up(self):
        await self._send_command("8002")

    async def volume_down(self):
        await self._send_command("8003")

    async def bass_up(self):
        await self._send_command("8000")

    async def bass_down(self):
        await self._send_command("8001")

    async def play_pause(self):
        await self._send_command("8004")

    async def input_bluetooth(self):
        await self._send_command("8101")

    async def input_aux(self):
        await self._send_command("8102")

    async def input_usb(self):
        await self._send_command("8103")

    async def bluetooth_pair(self):
        await self._send_command("8200")

    async def factory_reset(self):
        await self._send_command("8300")

    @staticmethod
    async def devices():
        scanner = AsyncBleakScanner(service_uuids=[SERVICE_UUID])
        async for device in scanner.async_discover():
            yield Z407Remote(device.address)


class Z407GUI:
    def __init__(self, root):
        self.root = root
        self.remote = None

        self.root.title("Z407 Remote")
        self.root.geometry("370x290")

        icon_path = get_resource_path("logi_logo.ico")
        if os.path.exists(icon_path):
            self.root.iconbitmap(icon_path)
            # Re-apply after CTk's delayed default icon assignment on Windows.
            self.root.after(250, lambda: self.root.iconbitmap(icon_path))

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        main_frame = ctk.CTkFrame(root)
        main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        self.connect_button = ctk.CTkButton(
            main_frame, text="Connect", command=self.connect_device
        )
        self.connect_button.grid(
            row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew"
        )

        self.play_pause_button = ctk.CTkButton(
            main_frame,
            text="Play/Pause",
            command=self.play_pause,
            state=ctk.DISABLED,
        )
        self.play_pause_button.grid(
            row=1, column=0, columnspan=2, padx=10, pady=10, sticky="ew"
        )

        self.volume_up_button = ctk.CTkButton(
            main_frame,
            text="Volume Up",
            command=self.volume_up,
            state=ctk.DISABLED,
        )
        self.volume_up_button.grid(row=2, column=0, padx=10, pady=10, sticky="ew")

        self.volume_down_button = ctk.CTkButton(
            main_frame,
            text="Volume Down",
            command=self.volume_down,
            state=ctk.DISABLED,
        )
        self.volume_down_button.grid(row=3, column=0, padx=10, pady=10, sticky="ew")

        self.bass_up_button = ctk.CTkButton(
            main_frame,
            text="Bass Up",
            command=self.bass_up,
            state=ctk.DISABLED,
        )
        self.bass_up_button.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        self.bass_down_button = ctk.CTkButton(
            main_frame,
            text="Bass Down",
            command=self.bass_down,
            state=ctk.DISABLED,
        )
        self.bass_down_button.grid(row=3, column=1, padx=10, pady=10, sticky="ew")

        self.source_var = ctk.StringVar(value="Bluetooth")
        self.source_menu = ctk.CTkOptionMenu(
            main_frame,
            variable=self.source_var,
            values=["Bluetooth", "Aux", "USB"],
            command=self.on_source_change,
        )
        self.source_menu.grid(row=4, column=0, padx=10, pady=10, sticky="ew")

        self.pair_button = ctk.CTkButton(
            main_frame,
            text="Pairing",
            command=self.bluetooth_pair,
            state=ctk.DISABLED,
        )
        self.pair_button.grid(row=4, column=1, padx=10, pady=10, sticky="ew")

        self.loop = asyncio.new_event_loop()
        self.loop_thread = Thread(target=self.loop.run_forever, daemon=True)
        self.loop_thread.start()

        self.disable_buttons()

    def _set_controls_state(self, state):
        for control in (
            self.play_pause_button,
            self.volume_up_button,
            self.volume_down_button,
            self.bass_up_button,
            self.bass_down_button,
            self.pair_button,
            self.source_menu,
        ):
            control.configure(state=state)

    def enable_buttons(self):
        self._set_controls_state(ctk.NORMAL)

    def disable_buttons(self):
        self._set_controls_state(ctk.DISABLED)

    def connect_device(self):
        asyncio.run_coroutine_threadsafe(self._connect_device(), self.loop)

    async def _connect_device(self):
        try:
            self.remote = await find_first_device()
            await self.remote.connect()
            self.enable_buttons()
            messagebox.showinfo("Success", "Connected to the device.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to connect: {e}")

    def play_pause(self):
        asyncio.run_coroutine_threadsafe(self.remote.play_pause(), self.loop)

    def volume_up(self):
        asyncio.run_coroutine_threadsafe(self.remote.volume_up(), self.loop)

    def volume_down(self):
        asyncio.run_coroutine_threadsafe(self.remote.volume_down(), self.loop)

    def bass_up(self):
        asyncio.run_coroutine_threadsafe(self.remote.bass_up(), self.loop)

    def bass_down(self):
        asyncio.run_coroutine_threadsafe(self.remote.bass_down(), self.loop)

    def on_source_change(self, selected_source):
        source_actions = {
            "Bluetooth": self.remote.input_bluetooth,
            "Aux": self.remote.input_aux,
            "USB": self.remote.input_usb,
        }
        action = source_actions.get(selected_source)
        if action is not None:
            asyncio.run_coroutine_threadsafe(action(), self.loop)

    def bluetooth_pair(self):
        asyncio.run_coroutine_threadsafe(self.remote.bluetooth_pair(), self.loop)

    def factory_reset(self):
        asyncio.run_coroutine_threadsafe(self.remote.factory_reset(), self.loop)


async def find_first_device():
    first_device = None
    while first_device is None:
        async for device in Z407Remote.devices():
            first_device = device
            break
    return first_device


if __name__ == "__main__":
    root = ctk.CTk()
    app = Z407GUI(root)
    root.mainloop()
