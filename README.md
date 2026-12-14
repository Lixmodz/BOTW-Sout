# BOTW-Sout

Aplicación Android independiente, dedicada únicamente a **The Legend of Zelda: Breath of the Wild**.

Este repositorio toma como referencia de organización el proyecto [Lixmodz/ComT-Deluxe](https://github.com/Lixmodz/ComT-Deluxe): perfil de un solo juego, motor fijado como dependencia, validación automática y compilaciones reproducibles con GitHub Actions. **No copia ni modifica ComT-Deluxe.**

## Base técnica

El motor Android es [BOTWRecompAndroid](https://github.com/mamcjr/BOTWRecompAndroid), integrado como submódulo en `vendor/botw-recomp-android` y fijado a un commit concreto. No es emulación de Switch ni usa nx2arm/Peanuts Native: es una recompilación Android específica de BOTW con backend Vulkan.

## Objetivo de BOTW-Sout

- Una sola experiencia y un solo juego; sin biblioteca multijuego.
- Interfaz y textos en español, con navegación vertical; el juego se ejecuta en horizontal.
- Selección de la carpeta extraída del juego y detección de versión.
- Estados verificables: carpeta seleccionada, versión reconocida, archivos comprobados y preparación completada.
- Preparación del código del juego en el dispositivo, con progreso real, etapa, tiempo transcurrido y errores.
- Opción de usar los archivos en su ubicación original cuando el motor lo permita, evitando una copia innecesaria.
- Ajustes de Vulkan/Turnip, resolución, rendimiento y controles, limitados a opciones que el motor realmente admita.
- Botón **Jugar** conectado al runtime real y diagnóstico/logs accesibles.

## Versiones del juego

El motor upstream documenta Recompiled Mode para las versiones 1.0.0, 1.6.0, 1.8.2 y 1.9.0. Native Mode es experimental y está probado con 1.0.0 y 1.9.0; no se marcarán las otras versiones como verificadas en ese modo.

## Regla de pruebas

Una APK compilada no significa que el juego funcione. Cada etapa debe comprobarse por separado: compilación de APK, instalación, detección de archivos, preparación del código, arranque, pantalla de título y entrada al mundo. Un cambio no se declara reparado solo por compilar.

## Archivos del juego y licencias

Usa únicamente archivos extraídos de tu propia copia. No se incluyen ni se suben al repositorio juegos, dumps, claves, firmware, DLC, saves ni código generado a partir de esos archivos. Se conservan los avisos y licencias de BOTWRecompAndroid y de sus dependencias. El código de generación de fotogramas LSFG se tratará conforme a GPL-3.0-or-later; la configuración de BOTW-Sout podrá excluirlo si se necesita una distribución MIT-compatible.

## Estado

Fundación del repositorio y fijación del motor. La APK y la jugabilidad siguen pendientes de validación en dispositivo.
