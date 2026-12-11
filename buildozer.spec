[app]
title = Piano Notes
package.name = pianonotes
package.domain = org.example
source.dir = .
source.include_exts = py,png
version = 0.1
requirements = python3,kivy
orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #1a1a1f
android.archs = arm64-v8a
android.api = 33
android.minapi = 21
android.accept_sdk_license = True
android.release_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 1
