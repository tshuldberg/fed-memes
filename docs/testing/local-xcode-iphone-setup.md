# Local Xcode + iPhone Testing Runbook (This Machine)

## Goal
Run `Fed Memes` on your connected iPhone from this machine and validate the core iMessage share flow:
1. Open Messages.
2. Tap `+`.
3. Open `Fed Memes`.
4. Search.
5. Send a meme/image to a friend.

## Preconditions
- Repository path: `/Users/trey/Desktop/Apps/fed-memes`
- iPhone connected to this Mac (USB recommended for first install)
- Xcode 16+ installed and signed in with your Apple ID
- Backend dependencies installed and environment configured

## Step 1: Start Backend Services
```bash
cd /Users/trey/Desktop/Apps/fed-memes
poetry install
cp .env.example .env
docker-compose up -d
python manage.py migrate
make seed
make dev
```

Keep the API running while testing.

## Step 2: Prepare iOS Project
```bash
cd /Users/trey/Desktop/Apps/fed-memes/FedMemes
xcodegen generate
open FedMemes.xcodeproj
```

In Xcode:
1. Select the `FedMemesMessages` scheme.
2. Open Signing and Capabilities and choose your Apple team.
3. Confirm the extension bundle identifier is unique for your team.

## Step 3: Set API URL for a Physical iPhone
If testing on a real iPhone, use your Mac LAN IP (not localhost):

```bash
ipconfig getifaddr en0
```

Set the iOS API base URL to:
- `http://<LAN_IP>:8000` for physical iPhone testing
- `http://127.0.0.1:8000` for simulator testing

Configure it in Xcode Build Settings for the `FedMemesMessages` target:
- `FED_MEMES_API_BASE_URL`

## Step 4: Deploy to iPhone
1. Unlock iPhone and trust this computer.
2. In Xcode, choose your connected iPhone as the run target.
3. Click Run and allow Developer Mode prompts on iPhone if shown.
4. Wait for Xcode to launch Messages with the extension installed.

## Step 5: Validate End-to-End iMessage Flow
1. Open or start a conversation with your friend.
2. Tap the `+` button left of the text entry field.
3. Tap `Fed Memes` in the iMessage app list.
4. Search for `cat` (or another common term).
5. Tap a result to insert it, then send it.
6. Confirm your friend receives and can view the meme/image.

## Step 6: Smoke Test Checklist
1. Extension opens from `+` without crashing.
2. Search returns results in under 2 seconds on normal network.
3. At least 2 memes/images can be inserted and sent.
4. Returned message content appears correctly for recipient.
5. No blocking errors appear in Xcode logs.

## Quick Troubleshooting
1. If `Fed Memes` is missing under `+`, tap `More` and enable it.
2. If device cannot reach API, verify phone and Mac are on same network and URL uses LAN IP.
3. If signing fails, reselect team and clean build folder in Xcode.
4. If extension crashes, capture Xcode console logs and reproduction steps.
