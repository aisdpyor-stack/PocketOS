# Controller test handoff

Use one session per acceptance target. Start a fresh session after a long break, a change of task or a completed test phase. Switching models keeps the existing conversation.

1. Record the goal and the conditions for passing.
2. List checks that passed, distinguishing simulated input from physical input.
3. Note failing combinations and the shortest useful error signature.
4. Record the last observed state with its time. Recheck the connected device, foreground app, rotation and listener before taking action.
5. Keep reusable commands with the code. Store full logs and screenshots outside the checkout.
6. Identify the next test and how to undo it.

## Physical controller checklist

Start with the stock launcher and record the initial rotation. Check the listener before replacing the USB cable with the controller. Test the home shortcut, short and long MODE presses, D-pad navigation, pointer movement, touch input and return to the launcher. Unplug the controller, reconnect the cable and check the listener log for that time interval. Repeat after reboot before claiming persistence.

## Troubleshooting notes

- A short Vulkan launch was insufficient to rule out a later crash. Test movement, saving and relaunch in a separate world. OpenGL passed those checks in the reference setup.
- Controlify 4.1.0 expected SDL_GetNumProperties on a runtime that lacked it. Version 3.5.3 interfered with menu touch. A local compatibility build still warned about SDL versions. Physical controls and sensors remain unverified.
- Stop at system authentication prompts. Keep the previous working app until installation and service binding are verified.

Publish reviewed source and sanitized instructions at the end of each phase. Keep credentials, personal inventories, game files, saves and raw device evidence local.
