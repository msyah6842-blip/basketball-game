[app]
title = Basketball
package.name = basketball
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg
version = 0.1
requirements = python3==3.11.9, hostpython3==3.11.9, pygame
orientation = landscape
fullscreen = 1
android.archs = arm64-v8a,armeabi-v7a
android.skip_update = True
android.build_tools_version = 37.0.0
android.accept_sdk_license = True
p4a.branch = v2024.01.21
[buildozer]
log_level = 2
warn_on_root = 1
