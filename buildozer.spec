name: Build Android APK

on:
  push:
    branches: [ main, master ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
    - name: Checkout code
      uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: '3.10'

    - name: Install system dependencies
      run: |
        sudo apt-get update
        sudo apt-get install -y build-essential git ffmpeg libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev libportmidi-dev libswscale-dev libavformat-dev libavcodec-dev zlib1g-dev openjdk-17-jdk

    - name: Install Python dependencies
      run: |
        python -m pip install --upgrade pip
        pip install "buildozer==1.5.0" "cython<3.0"

    - name: Fix Android build-tools (bypass bug)
      run: |
        # Создаём папку build-tools и симлинк на нужную версию
        mkdir -p /home/runner/.buildozer/android/platform/android-sdk/build-tools/34.0.0
        # Скачиваем и устанавливаем правильные build-tools вручную
        yes | /home/runner/.buildozer/android/platform/android-sdk/tools/bin/sdkmanager --sdk_root=/home/runner/.buildozer/android/platform/android-sdk "build-tools;34.0.0"
        # Создаём симлинк, чтобы buildozer нашёл aidl
        ln -sf /home/runner/.buildozer/android/platform/android-sdk/build-tools/34.0.0/aidl /usr/local/bin/aidl

    - name: Build APK
      run: buildozer android debug

    - name: Upload APK
      uses: actions/upload-artifact@v4
      with:
        name: ES_EG-Android-APK
        path: bin/*.apk
