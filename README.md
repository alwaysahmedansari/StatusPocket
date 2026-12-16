# StatusPocket — four-file bootstrap

Provisional name and blue/slate Material 3 palette. This repository fetches and patches the MIT-licensed native StatusSaver project at an exact upstream commit, then builds a debug APK using GitHub Actions. Original Kotlin namespace retained; distinct application ID `com.ahmedansari.statuspocket` (debug suffix inherited). Original icon, layouts, status saving, previews, WhatsApp/Business switching, Saved and Direct Chat remain upstream features. No custom notification listener or deleted-chat recovery is implemented. Tools contains a shortcut to the phone's notification settings; native history availability varies by Android version and manufacturer, and must be enabled by the device owner. No additional permissions are requested. Only save media you have permission to keep.

## Build
1. Upload these four files at their exact relative paths to a new GitHub repository on `main` (include `.github`).
2. Open Actions → Build StatusPocket → Run workflow, or push to main.
3. After green tests/lint/build, download `StatusPocket-debug-and-source` and extract the APK. Debug signing is not a Play Store release signature.
4. Test folder selection, previews, gallery saving, WhatsApp Business switching, dark/light theme, notification settings navigation on your device.

## Source and credits
- [ridhozahrann/StatusSaver](https://github.com/ridhozahrann/StatusSaver) (MIT, pinned `f2f0b4481addfc2e278fb8b95151648a0b036be2`); the original license is included unchanged in the source and artifact.
- [PBhadoo/WASSaver-Android](https://github.com/PBhadoo/WASSaver-Android) is feature inspiration only. No source copied; no license assumed.

## Verification limits
`python3 tools/test_app.py` exercises the patch with synthetic fixtures. GitHub Actions performs actual pinned-source patch validation, Android unit tests, lint and APK assembly. This bootstrap has not been compiled or tested on a device locally. A fresh application ID installs separately. The final APK and full patched source are generated in CI, not included in this four-file ZIP. Upstream's launcher icon and storage folder names are unchanged at this stage.
