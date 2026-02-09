# Technical Tester Setup Guide

## Purpose
Use this guide for semi-technical testers who can run a local clone or verify a staging/TestFlight build with deeper troubleshooting.

## Readiness Gate
Before sharing this guide, confirm:
- Stage 1 backend API is implemented and reachable.
- Stage 2 iMessage MVP is implemented and buildable.
- `.env.example` and iOS config values are current.

## Setup Path A (Recommended): TestFlight + Staging API
Use this for testers without a local development environment.

1. Install TestFlight from the App Store.
2. Accept the `Fed Memes` TestFlight invite.
3. Install the app and open Messages.
4. Tap `+`, then open `Fed Memes`.
5. Search and send at least two memes/images.
6. Report failures with screenshot, time, query string, and iOS version.

## Setup Path B: Local Clone + Xcode
Use this when the tester has a Mac and can build from source.

### Prerequisites
- macOS with Xcode 16+
- iPhone on iOS 17+ (or iOS simulator)
- Apple ID configured in Xcode
- Python 3.12+, Docker, and Poetry

### Backend
```bash
cd /Users/trey/Desktop/Apps
git clone <repo-url> fed-memes
cd /Users/trey/Desktop/Apps/fed-memes
poetry install
cp .env.example .env
docker-compose up -d
python manage.py migrate
make seed
make dev
```

### iOS Project
```bash
cd /Users/trey/Desktop/Apps/fed-memes/FedMemes
xcodegen generate
open FedMemes.xcodeproj
```

### API Base URL
Use one of these values:
1. iOS simulator build: `http://127.0.0.1:8000`
2. Physical iPhone build: `http://<mac-lan-ip>:8000`

Find LAN IP:
```bash
ipconfig getifaddr en0
```

Set the value in Xcode under target Build Settings:
- `FedMemesMessages` target
- user-defined setting `FED_MEMES_API_BASE_URL`

### Build + Test Flow
1. In Xcode, pick the `FedMemesMessages` scheme.
2. Select simulator or connected iPhone as target.
3. Run the scheme and let Xcode open Messages.
4. In Messages, tap `+` and open `Fed Memes`.
5. Search for `cat`, insert a result, and send.
6. Repeat with a second query and confirm both messages arrive correctly.

## Minimum Bug Report Format
Collect these fields for any issue:
- Device model and iOS version
- Build source (`TestFlight` or `Local Xcode`)
- Exact query string used
- Timestamp and timezone
- Screenshot or short screen recording
- Expected result vs actual result
