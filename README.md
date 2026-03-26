# Automatización de switch Cisco (Parte 1)

Proyecto de entrevista: interfaz en **Tkinter** y automatización con **Netmiko** para configurar VLANs y hostname en un switch Cisco real.

## Requisitos

- Python 3.10 o superior
- Acceso por SSH al switch (usuario con permisos de configuración)

## Instalación

```powershell
cd Automatizacion-ML
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Ejecución

```powershell
python main.py
```

1. **Paso 1 — Conexión:** introduce la IP del switch, usuario y contraseña. Pulsa *Conectar y continuar* para validar la sesión SSH con Netmiko.
2. **Paso 2 — Configuración:** edita los nombres de las VLANs 10, 20 y 50, el hostname y el resto de opciones que se vayan añadiendo en siguientes versiones.

## Notas

- El tipo de dispositivo por defecto es `cisco_ios` (IOS/IOS-XE vía SSH).
- Los backups y la aplicación completa de la configuración se documentarán conforme se añadan al repositorio.
