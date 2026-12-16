#!/usr/bin/env sh
set -eu
if [ ! -d "${ANDROID_SDK_ROOT:-${ANDROID_HOME:-/no-sdk}}/platforms/android-36" ]; then
  echo 'Android SDK API 36 not found; install via Android Studio SDK Manager.' >&2
  exit 2
fi
if [ -x ./gradlew ] && [ -f gradle/wrapper/gradle-wrapper.jar ]; then
  ./gradlew --no-daemon assembleDebug
elif command -v gradle >/dev/null 2>&1; then
  gradle --no-daemon assembleDebug
else
  echo 'Gradle 8.14.1 absent. Install Android Studio/Gradle or use optional GitHub Actions.' >&2
  echo 'Not creating a fake APK.' >&2
  exit 3
fi
printf 'APK expected at app/build/outputs/apk/debug/app-debug.apk\n'
