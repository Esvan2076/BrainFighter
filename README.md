# BCI Game Controller

Este proyecto es un sistema de control basado en interfaces cerebro-computadora (**BCI**) desarrollado originalmente para el **Br41n.io Designers Hackathon (Edición Spring 2026)**. 

El objetivo principal es permitir el control de un videojuego en **Godot** mediante señales EEG capturadas con una **Unicorn Board**, traduciendo la energía cerebral en comandos de acción (Saltar/Disparar) en tiempo real.

## Contexto del Proyecto
Nacido en el frenesí de un hackathon, **Brain Fighter** utiliza procesamiento de señales digitales para filtrar el ruido y detectar picos de actividad muscular/mental (clench/concentración) que se envían vía **UDP** a un motor de videojuegos.

## Características Técnicas
- **Filtros Digitales:** Implementación de filtros pasabanda (5-50Hz) y eliminación de ruido ambiental (60Hz).
- **Calibración Dinámica:** Sistema de 3 fases (Reposo, Pies, Manos) que calcula umbrales mediante percentiles (70th-95th) para adaptarse a la señal de cada usuario.
- **Protección de Descenso:** Lógica de "cerrojo" para evitar falsos disparos cuando la señal de energía está cayendo después de una acción intensa.

## Instalación y Uso

1. **Requisitos:** Tener instalado Python 3.9+ y las dependencias:
   ```bash
   pip install numpy pyqtgraph PyQt6 brainflow
   ```

2. **Hardware:** Conecta tu Unicorn Board y asegúrate de conocer el puerto COM.

3. **Ejecución:**
   ```bash
   # Edita el puerto COM en src/main.py y luego corre:
   python src/main.py
   ```

4. **En el juego:**
   - Presiona **'C'** para iniciar la calibración.
   - Sigue las instrucciones en pantalla: Quédate quieto -> Mueve pies (Salto) -> Mueve manos (Disparo).
   - ¡A jugar!
