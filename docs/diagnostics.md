# Android diagnostics

Use Python 3.10+ and Android platform-tools on PATH or in a platform-tools folder beside the checkout. The probe accepts exactly one authorized V2309A. Run from the project root.

```sh
python tools/test_pocket.py
python tools/pocket.py doctor
python tools/pocket.py status
python tools/pocket.py apps
python tools/pocket.py games
python tools/pocket.py ui --package com.tungsten.fcl
python tools/pocket.py find --package com.tungsten.fcl --label Play
python tools/pocket.py screenshot --package com.tungsten.fcl
python tools/pocket.py logs --package com.tungsten.fcl --match SDL
python tools/pocket.py monitor --package com.tungsten.fcl --seconds 90
```

Use the exact package returned by apps. The games filter recognizes selected runners, not individual ROMs. Add --preview to screenshot on Windows for an 800 px thumbnail. Screenshots and filtered-process log buffers stay under ../deepseek-work/evidence/pocket. They may contain personal data. Review before sharing. UI inspection uses Android accessibility nodes and can miss game surfaces.

Only tap sends input. Replace find with tap after verifying the intended button. It requires a supported gaming package, stable foreground and a unique clickable label or resource ID. Never use it for purchases, permissions or system dialogs. Verify the result separately. Monitor polls focus and the running process log buffer, stops on errors and does not measure frame rates or recover logs from a dead process.

See [physical controller acceptance](controller-handoff.md).
