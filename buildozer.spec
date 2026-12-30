[app]
title = ES_EG
package.name = eseg
package.domain = org.eseg
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,ico
version = 1.0
requirements = python3==3.10.10,kivy,sympy
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
