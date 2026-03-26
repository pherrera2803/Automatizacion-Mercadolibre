"""
Frontend Tkinter: paso 1 credenciales SSH, paso 2 datos de VLANs y hostname.
La aplicación de comandos al switch se añadirá en iteraciones posteriores.
"""

from __future__ import annotations

import copy
import tkinter as tk
from tkinter import messagebox, ttk

from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException


# Valores por defecto según el enunciado de la prueba
DEFAULT_VLAN = {
    10: "VLAN_DATOS",
    20: "VLAN_VOZ",
    50: "VLAN_SEGURIDAD",
}
DEFAULT_HOSTNAME = "SWITCH_AUTOMATIZADO"


class CiscoConfigApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Configuración Cisco — VLANs y hostname")
        self.minsize(520, 420)
        self.resizable(True, True)

        self._device_type = tk.StringVar(value="cisco_ios")
        self._host = tk.StringVar()
        self._username = tk.StringVar()
        self._password = tk.StringVar()

        # Parámetros listos para ConnectHandler tras validar SSH en el paso 1
        self._device_params: dict | None = None

        self._vlan_names: dict[int, tk.StringVar] = {
            vid: tk.StringVar(value=name) for vid, name in DEFAULT_VLAN.items()
        }
        self._hostname = tk.StringVar(value=DEFAULT_HOSTNAME)

        self._container = ttk.Frame(self, padding=12)
        self._container.pack(fill=tk.BOTH, expand=True)

        self._frame_connection: ttk.Frame | None = None
        self._frame_config: ttk.Frame | None = None
        self._label_session: ttk.Label | None = None

        self._build_connection_step()
        self._show_connection_only()

    def _build_connection_step(self) -> None:
        self._frame_connection = ttk.LabelFrame(
            self._container, text="1. Conexión al switch", padding=12
        )
        row = 0
        ttk.Label(self._frame_connection, text="IP o hostname:").grid(
            row=row, column=0, sticky=tk.W, pady=4
        )
        ttk.Entry(self._frame_connection, textvariable=self._host, width=36).grid(
            row=row, column=1, sticky=tk.EW, pady=4
        )
        row += 1
        ttk.Label(self._frame_connection, text="Usuario:").grid(
            row=row, column=0, sticky=tk.W, pady=4
        )
        ttk.Entry(self._frame_connection, textvariable=self._username, width=36).grid(
            row=row, column=1, sticky=tk.EW, pady=4
        )
        row += 1
        ttk.Label(self._frame_connection, text="Contraseña:").grid(
            row=row, column=0, sticky=tk.W, pady=4
        )
        ttk.Entry(
            self._frame_connection,
            textvariable=self._password,
            width=36,
            show="*",
        ).grid(row=row, column=1, sticky=tk.EW, pady=4)
        row += 1
        ttk.Label(self._frame_connection, text="Tipo Netmiko:").grid(
            row=row, column=0, sticky=tk.W, pady=4
        )
        ttk.Entry(self._frame_connection, textvariable=self._device_type, width=36).grid(
            row=row, column=1, sticky=tk.EW, pady=4
        )
        self._frame_connection.columnconfigure(1, weight=1)

        btn_row = ttk.Frame(self._frame_connection)
        btn_row.grid(row=row + 1, column=0, columnspan=2, pady=(16, 0))
        ttk.Button(
            btn_row,
            text="Conectar y continuar",
            command=self._on_connect,
        ).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text="Salir", command=self.destroy).pack(side=tk.LEFT)

    def _build_config_step(self) -> None:
        self._frame_config = ttk.LabelFrame(
            self._container, text="2. VLANs y hostname", padding=12
        )
        row = 0
        for vid in (10, 20, 50):
            ttk.Label(self._frame_config, text=f"Nombre VLAN {vid}:").grid(
                row=row, column=0, sticky=tk.W, pady=4
            )
            ttk.Entry(
                self._frame_config, textvariable=self._vlan_names[vid], width=40
            ).grid(row=row, column=1, sticky=tk.EW, pady=4)
            row += 1

        ttk.Label(self._frame_config, text="Hostname del switch:").grid(
            row=row, column=0, sticky=tk.W, pady=4
        )
        ttk.Entry(self._frame_config, textvariable=self._hostname, width=40).grid(
            row=row, column=1, sticky=tk.EW, pady=4
        )
        row += 1

        self._frame_config.columnconfigure(1, weight=1)

        self._label_session = ttk.Label(self._frame_config, text="", wraplength=480)
        self._label_session.grid(
            row=row + 1, column=0, columnspan=2, sticky=tk.W, pady=(8, 0)
        )

        hint = (
            "Los cambios se aplicarán al switch en una siguiente versión del script "
            "(comandos Netmiko, guardado en NVRAM, backup y validación)."
        )
        ttk.Label(self._frame_config, text=hint, wraplength=480).grid(
            row=row + 2, column=0, columnspan=2, sticky=tk.W, pady=(12, 0)
        )

        btn_row = ttk.Frame(self._frame_config)
        btn_row.grid(row=row + 3, column=0, columnspan=2, pady=(16, 0))
        ttk.Button(
            btn_row,
            text="Volver a credenciales",
            command=self._back_to_connection,
        ).pack(side=tk.LEFT)

    def _show_connection_only(self) -> None:
        if self._frame_config is not None:
            self._frame_config.pack_forget()
        assert self._frame_connection is not None
        self._frame_connection.pack(fill=tk.BOTH, expand=True)

    def _show_config_step(self) -> None:
        if self._frame_config is None:
            self._build_config_step()
        assert self._frame_connection is not None
        assert self._frame_config is not None
        if self._label_session is not None and self._device_params is not None:
            host = self._device_params.get("host", "")
            user = self._device_params.get("username", "")
            dtype = self._device_params.get("device_type", "")
            self._label_session.configure(
                text=f"Sesión validada: {user}@{host}  (Netmiko: {dtype})"
            )
        self._frame_connection.pack_forget()
        self._frame_config.pack(fill=tk.BOTH, expand=True)

    def _on_connect(self) -> None:
        host = self._host.get().strip()
        user = self._username.get().strip()
        password = self._password.get()
        dtype = self._device_type.get().strip() or "cisco_ios"

        if not host or not user:
            messagebox.showwarning(
                "Datos incompletos",
                "Indica la IP o hostname y el usuario.",
                parent=self,
            )
            return

        device = {
            "device_type": dtype,
            "host": host,
            "username": user,
            "password": password,
            "secret": password,
        }

        try:
            conn = ConnectHandler(**device)
            conn.disconnect()
        except NetmikoTimeoutException:
            messagebox.showerror(
                "Conexión",
                "Tiempo de espera agotado. Comprueba IP, routing y que SSH esté habilitado.",
                parent=self,
            )
            return
        except NetmikoAuthenticationException:
            messagebox.showerror(
                "Conexión",
                "Usuario o contraseña incorrectos, o acceso denegado.",
                parent=self,
            )
            return
        except Exception as exc:  # noqa: BLE001 — mostrar fallo Netmiko/SSH al usuario
            messagebox.showerror(
                "Conexión",
                f"No se pudo conectar:\n{exc}",
                parent=self,
            )
            return

        self._device_params = copy.deepcopy(device)
        self._show_config_step()

    def _back_to_connection(self) -> None:
        self._device_params = None
        self._show_connection_only()


def main() -> None:
    app = CiscoConfigApp()
    app.mainloop()


if __name__ == "__main__":
    main()
