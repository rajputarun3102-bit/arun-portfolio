package com.example.smartmessagefrauddetection;

import android.media.MediaPlayer;
import android.os.Bundle;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

import java.util.Locale;

public class ResultActivity extends AppCompatActivity {

    private MediaPlayer mediaPlayer;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_result);

        TextView resultStatus = findViewById(R.id.resultStatus);
        TextView resultRisk = findViewById(R.id.resultRisk);
        TextView resultConfidence = findViewById(R.id.resultConfidence);
        TextView resultKeywords = findViewById(R.id.resultKeywords);
        LinearLayout mainLayout = findViewById(R.id.resultMainLayout);
        Button backBtn = findViewById(R.id.backBtn);

        // Get data from Intent
        String status = getIntent().getStringExtra("status");
        String risk = getIntent().getStringExtra("risk");
        String keywords = getIntent().getStringExtra("keywords");
        float mlScore = getIntent().getFloatExtra("mlScore", 0.0f);
        int bgColor = getIntent().getIntExtra("bgColor", android.R.color.holo_blue_light);

        // Set UI
        resultStatus.setText(status);
        resultRisk.setText("Risk Level: " + risk);
        
        // Display AI Confidence
        int confidencePercent = (int) (mlScore * 100);
        if (mlScore < 0) {
            resultConfidence.setText("AI Model: Not Loaded");
        } else {
            resultConfidence.setText(String.format(Locale.getDefault(), "AI Confidence: %d%%", confidencePercent));
        }

        resultKeywords.setText("Detected Keywords: \n" + keywords);
        mainLayout.setBackgroundResource(bgColor);

        // Play Sound based on Risk Level
        playSound(risk);

        backBtn.setOnClickListener(v -> finish());
    }

    private void playSound(String risk) {
        int soundResId = 0;

        if ("LOW RISK".equals(risk)) {
            soundResId = getResources().getIdentifier("safe_sound", "raw", getPackageName());
        } else if ("MEDIUM RISK".equals(risk)) {
            soundResId = getResources().getIdentifier("warning_sound", "raw", getPackageName());
        } else if ("HIGH RISK".equals(risk)) {
            soundResId = getResources().getIdentifier("danger_sound", "raw", getPackageName());
        }

        if (soundResId != 0) {
            try {
                mediaPlayer = MediaPlayer.create(this, soundResId);
                if (mediaPlayer != null) {
                    mediaPlayer.start();
                }
            } catch (Exception e) {
                e.printStackTrace();
            }
        }
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (mediaPlayer != null) {
            mediaPlayer.release();
            mediaPlayer = null;
        }
    }
}
