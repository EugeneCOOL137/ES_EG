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

    - name: Patch buildozer to use stable build-tools
      run: |
        # Находим путь к установленному buildozer
        BUILDIZER_PATH=$(python -c "import buildozer; import os; print(os.path.dirname(buildozer.__file__))")
        # Заменяем 38.0.0rc2 на 34.0.0 в исходном коде
        sed -i 's/38.0.0rc2/34.0.0/g' $BUILDIZER_PATH/targets/android.py
        echo "Patched: $(grep 'build-tools' $BUILDIZER_PATH/targets/android.py | head -3)"

    - name: Pre-install Android SDK components
      run: |
        yes | /home/runner/.buildozer/android/platform/android-sdk/tools/bin/sdkmanager --sdk_root=/home/runner/.buildozer/android/platform/android-sdk "build-tools;34.0.0" "platforms;android-33" "platform-tools"
        ln -sf /home/runner/.buildozer/android/platform/android-sdk/build-tools/34.0.0/aidl /usr/local/bin/aidl

    - name: Build APK
      run: buildozer android debug

    - name: Upload APK
      uses: actions/upload-artifact@v4
      with:
        name: ES_EG-Android-APK
        path: bin/*.apk
