package com.example.smartmessagefrauddetection.ml;

import android.content.Context;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.HashMap;

public class FraudClassifier {

    private HashMap<String, Float> wordWeights = new HashMap<>();

    public FraudClassifier(Context context) {
        loadVocabulary(context);
    }

    private void loadVocabulary(Context context) {
        try {
            BufferedReader reader = new BufferedReader(
                    new InputStreamReader(context.getAssets().open("vocab.txt"))
            );

            String line;
            float weight = 0.5f;

            while ((line = reader.readLine()) != null) {
                wordWeights.put(line.trim(), weight);
                weight += 0.1f;
            }

            reader.close();

        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public float classify(String message) {
        message = message.toLowerCase();

        float score = 0;

        for (String word : wordWeights.keySet()) {
            if (message.contains(word)) {
                score += wordWeights.get(word);
            }
        }

        return Math.min(score / 5f, 1.0f);
    }
}