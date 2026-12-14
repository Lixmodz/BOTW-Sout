# Construir BOTW-Sout

## 1. Obtener el código

Clona el repositorio con sus submódulos:

```bash
git clone --recurse-submodules https://github.com/Lixmodz/BOTW-Sout.git
cd BOTW-Sout
```

Si ya se clonó sin submódulos:

```bash
git submodule update --init --recursive
```

El motor está fijado en `vendor/botw-recomp-android`; no se copia ni se modifica el repositorio ComT-Deluxe.

## 2. Entorno de compilación

El motor upstream requiere JDK 17, Android SDK/NDK, CMake 3.30.4 y Ninja. La versión de NDK fijada por el proyecto upstream es 30.0.16248370.

## 3. Compilar dependencias Android

Desde la raíz de BOTW-Sout:

```bash
cd vendor/botw-recomp-android
bash android/deps/build_deps.sh
```

Este paso construye las bibliotecas Android necesarias para el runtime.

## 4. Compilar APK de prueba

```bash
cd android/botwrecompandroid
./gradlew assembleStandardDebug
```

Salida upstream inicial:

`app/build/outputs/apk/standard/debug/app-standard-debug.apk`

La primera APK sirve para validar la cadena de compilación. Después se aplicará la identidad y la interfaz propia de BOTW-Sout; no se dará por terminada la app solo por cambiar el nombre del paquete.

## 5. Preparar el juego en el teléfono

La preparación utiliza el flujo de BOTWRecompAndroid. Recompiled Mode genera el código del juego en el teléfono una vez por instalación/configuración. Native Mode evita esa compilación, pero es experimental y tiene una matriz de versiones más limitada.

Usa archivos extraídos de tu propia copia. No subas a GitHub ni a Actions archivos del juego, claves, firmware, DLC, partidas ni código generado.

## 6. Pruebas obligatorias

Registrar por separado:
1. APK construida correctamente.
2. APK instalada y abierta.
3. Carpeta detectada y versión identificada.
4. Archivos validados.
5. Preparación del código terminada, con progreso y logs reales.
6. Juego iniciado.
7. Pantalla de título visible.
8. Entrada al mundo y sesión estable.

La prueba final se realiza en el POCO F7 Ultra / Adreno 830 con el driver registrado en el log. Una compilación exitosa no sustituye estas pruebas.
