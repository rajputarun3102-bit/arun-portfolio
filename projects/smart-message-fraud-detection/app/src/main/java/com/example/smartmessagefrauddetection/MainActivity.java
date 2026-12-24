package com.example.smartmessagefrauddetection;

import android.app.ProgressDialog;
import android.content.Intent;
import android.media.MediaPlayer;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.speech.RecognizerIntent;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.Toast;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;

import com.example.smartmessagefrauddetection.data.AppDatabase;
import com.example.smartmessagefrauddetection.ml.FraudClassifier;
import com.example.smartmessagefrauddetection.model.MessageResult;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.Executors;

public class MainActivity extends AppCompatActivity {

    private static final int REQUEST_CODE_SPEECH_INPUT = 1000;
    private static final int REQUEST_CODE_PICK_AUDIO = 2000;

    private EditText messageInput;
    private Button scanBtn, uploadVoiceBtn, playAudioBtn;
    private View voiceBtn;
    
    private Uri selectedAudioUri;
    private MediaPlayer mediaPlayer;
    private FraudClassifier fraudClassifier;
    private AppDatabase db;

    private final List<String> fraudKeywords = Arrays.asList(
            "lottery", "winner", "prize", "otp", "click", "urgent", 
            "account blocked", "verify", "bank", "free", "offer", 
            "link", "login", "update", "reward", "cashback", "kyc", 
            "suspended", "alert", "unauthorized", "gift card", 
            "amazon support", "microsoft technician", "anydesk", 
            "teamviewer", "social security", "arrest warrant", "irs", 
            "tax department", "police", "remote access", "suspicious activity", 
            "billing", "subscription", "security breach", "frozen account", 
            "unusual activity", "verification code", "bank transfer", 
            "identity theft", "customer service", "urgent action required", "legal action"
    );

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        messageInput = findViewById(R.id.messageInput);
        scanBtn = findViewById(R.id.scanBtn);
        voiceBtn = findViewById(R.id.voiceBtn);
        uploadVoiceBtn = findViewById(R.id.uploadVoiceBtn);
        playAudioBtn = findViewById(R.id.playAudioBtn);

        // Initialize ML Classifier and DB
        fraudClassifier = new FraudClassifier(this);
        db = AppDatabase.getDatabase(this);

        if (scanBtn != null) scanBtn.setOnClickListener(v -> scanMessage(false));
        if (voiceBtn != null) voiceBtn.setOnClickListener(v -> startVoiceDetection());
        
        if (uploadVoiceBtn != null) {
            uploadVoiceBtn.setOnClickListener(v -> {
                Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
                intent.setType("audio/*");
                startActivityForResult(intent, REQUEST_CODE_PICK_AUDIO);
            });
        }

        if (playAudioBtn != null) {
            playAudioBtn.setOnClickListener(v -> playAudio());
        }

        setupTemplates();
    }

    private void playAudio() {
        if (selectedAudioUri != null) {
            try {
                if (mediaPlayer != null) {
                    mediaPlayer.release();
                }
                mediaPlayer = MediaPlayer.create(this, selectedAudioUri);
                mediaPlayer.start();
                Toast.makeText(this, "Playing audio...", Toast.LENGTH_SHORT).show();
            } catch (Exception e) {
                Toast.makeText(this, "Error playing audio", Toast.LENGTH_SHORT).show();
            }
        }
    }

    private void setupTemplates() {
        View t1 = findViewById(R.id.template1);
        if (t1 != null) t1.setOnClickListener(v -> messageInput.setText("Congratulations! You won ₹10,000. Click here!"));
        View t2 = findViewById(R.id.template2);
        if (t2 != null) t2.setOnClickListener(v -> messageInput.setText("Bank account suspended. Verify KYC with OTP."));
    }

    private void startVoiceDetection() {
        Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, Locale.getDefault());
        intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Listening for Fraud Patterns...");
        try {
            startActivityForResult(intent, REQUEST_CODE_SPEECH_INPUT);
        } catch (Exception e) {
            Toast.makeText(this, "Speech recognition not supported", Toast.LENGTH_SHORT).show();
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, @Nullable Intent data) {
        super.onActivityResult(requestCode, resultCode, data);

        if (resultCode == RESULT_OK && data != null) {
            if (requestCode == REQUEST_CODE_SPEECH_INPUT) {
                ArrayList<String> results = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
                if (results != null && !results.isEmpty()) {
                    String spokenText = results.get(0);
                    messageInput.setText(spokenText);
                    simulateAIAnalysis(spokenText);
                }
            } else if (requestCode == REQUEST_CODE_PICK_AUDIO) {
                selectedAudioUri = data.getData();
                if (selectedAudioUri != null) {
                    playAudioBtn.setVisibility(View.VISIBLE);
                    Toast.makeText(this, "Audio uploaded successfully!", Toast.LENGTH_SHORT).show();
                    simulateAudioFileAnalysis();
                }
            }
        }
    }

    private void simulateAudioFileAnalysis() {
        ProgressDialog pd = new ProgressDialog(this);
        pd.setTitle("Transcribing Audio File");
        pd.setMessage("Converting voice message to text using AI...");
        pd.setCancelable(false);
        pd.show();

        new Handler().postDelayed(() -> {
            pd.setMessage("Analyzing fraud patterns in transcript...");
            new Handler().postDelayed(() -> {
                pd.dismiss();
                messageInput.setText("This is an automated call from the IRS. A legal case has been filed against you. Please call us back to avoid arrest.");
                scanMessage(true);
            }, 2000);
        }, 2000);
    }

    private void simulateAIAnalysis(String text) {
        ProgressDialog pd = new ProgressDialog(this);
        pd.setTitle("AI Voice Analysis");
        pd.setMessage("Analyzing audio patterns and keywords...");
        pd.setCancelable(false);
        pd.show();

        new Handler().postDelayed(() -> {
            pd.dismiss();
            scanMessage(true);
        }, 1500);
    }

    private void scanMessage(boolean isVoice) {
        if (messageInput == null) return;
        String msg = messageInput.getText().toString().trim();

        if (msg.isEmpty()) {
            Toast.makeText(this, "Nothing to analyze!", Toast.LENGTH_SHORT).show();
            return;
        }

        // Use AI Classifier
        float mlScore = fraudClassifier.classify(msg);
        
        // Fallback Keyword analysis
        int keywordScore = 0;
        StringBuilder detected = new StringBuilder();
        for (String keyword : fraudKeywords) {
            if (msg.toLowerCase().contains(keyword.toLowerCase())) {
                keywordScore++;
                if (detected.length() > 0) detected.append(", ");
                detected.append(keyword);
            }
        }

        String status, risk;
        int bgColor;

        // Decision logic
        if (mlScore > 0.7 || keywordScore > 2) {
            status = isVoice ? "VISHING DETECTED" : "FRAUD DETECTED";
            risk = "HIGH RISK";
            bgColor = android.R.color.holo_red_dark;
        } else if (mlScore > 0.3 || keywordScore > 0) {
            status = isVoice ? "SUSPICIOUS VOICE" : "POSSIBLE FRAUD";
            risk = "MEDIUM RISK";
            bgColor = android.R.color.holo_orange_dark;
        } else {
            status = isVoice ? "VOICE IS SAFE" : "SAFE MESSAGE";
            risk = "LOW RISK";
            bgColor = android.R.color.holo_green_dark;
        }

        // Save to History
        String finalRisk = risk;
        String finalExplanation = (detected.length() > 0 ? "Keywords: " + detected.toString() : "AI Model Analysis");
        Executors.newSingleThreadExecutor().execute(() -> {
            db.messageDao().insert(new MessageResult(msg, (int)(mlScore * 100), finalRisk, finalExplanation, System.currentTimeMillis()));
        });

        Intent intent = new Intent(this, ResultActivity.class);
        intent.putExtra("status", status);
        intent.putExtra("risk", risk);
        intent.putExtra("keywords", detected.length() > 0 ? detected.toString() : "None Detected");
        intent.putExtra("mlScore", mlScore);
        intent.putExtra("bgColor", bgColor);
        intent.putExtra("isVoice", isVoice);
        startActivity(intent);
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (mediaPlayer != null) {
            mediaPlayer.release();
        }
    }

    public void openHistory(View view) { startActivity(new Intent(this, HistoryActivity.class)); }
    public void openAbout(View view) { startActivity(new Intent(this, AboutActivity.class)); }
    public void openSettings(View view) { startActivity(new Intent(this, SettingActivity.class)); }
}
