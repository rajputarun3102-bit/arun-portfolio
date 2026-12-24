# Smart Message Fraud Detection

Android application prototype by Arun Rajput that flags potentially suspicious messages and explains the risk indicators.

## Features
- Text message analysis with keyword-based risk scoring and explanations.
- Speech-to-text input using Android's speech recognition service.
- Audio upload and simulated fraud analysis (not a trained audio classifier).
- Scan history stored locally using Room.
- Login, signup, result, history, settings and about screens.

## Stack
Java, Android Studio, XML layouts, Android SDK 35, Room/SQLite, Gradle.

## Run locally
1. Open this folder as a project in Android Studio.
2. Install Android SDK 35 and use a compatible JDK (17 recommended for Android Gradle Plugin).
3. Sync Gradle, then run on an emulator or Android phone (Android 7.0+).
4. Use dummy input to try the local demo login.

The provided app uses heuristic scoring, not a verified probability of fraud. It should not be relied upon as a fraud prevention guarantee. The published version omits unused Firebase configuration and dependencies, removes the hard-coded administrator credential, and keeps demo login only. Production authentication and validated machine learning are future work.

[Portfolio screenshots](../../assets/projects/smart-message-fraud-detection/)
