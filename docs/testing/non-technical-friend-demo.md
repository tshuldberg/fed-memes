# Non-Technical Friend Demo Guide (iMessage)

## Purpose
Use this guide for testers who should demo `Fed Memes` without Xcode or command-line setup.

## Readiness Gate
Run this flow only after all of the following are true:
- A TestFlight build is available for `Fed Memes`.
- The backend API is deployed (staging or production) and has safe seed content.
- The iMessage extension appears in Messages as `Fed Memes`.

## What the Tester Needs
- iPhone with iOS 17 or newer
- Apple ID signed into the App Store
- Internet connection
- TestFlight app installed

## 5-Minute Setup
1. Open the TestFlight invite link you send.
2. Tap `Accept`, then tap `Install` for `Fed Memes`.
3. Open `Messages` and open any conversation.
4. Tap the `+` button to the left of the text entry field.
5. Tap `Fed Memes` in the app list. If it is hidden, tap `More` and enable it.
6. Search for a term like `cat`, `happy`, or `reaction`.
7. Tap a meme/image to insert it, then send the message.

## Demo Checklist
1. Send one meme from a search query.
2. Send one meme from the default/trending view.
3. Confirm the recipient receives both messages correctly.
4. Confirm scrolling and search feel responsive.

## Common Fixes
1. If `Fed Memes` is missing under `+`, open `More`, enable it, and pin it.
2. If search returns nothing, retry with `cat` or switch networks.
3. If send fails, force-close Messages and retry.
4. If install fails, delete and reinstall from TestFlight.

## Text Message Template for Inviting a Tester
Use this message as-is:

`Can you test Fed Memes for me? Install from this TestFlight link: <link>. In Messages tap +, open Fed Memes, search "cat", choose one meme, and send it to me.`
