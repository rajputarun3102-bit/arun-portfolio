package com.example.smartmessagefrauddetection.utils;

import com.example.smartmessagefrauddetection.model.MessageResult;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class FraudDetector {

    private static final Map<String, Integer> WEIGHTS = new HashMap<String, Integer>() {{
        put("otp", 40);
        put("urgent", 30);
        put("immediately", 30);
        put("verify", 25);
        put("account", 20);
        put("bank", 20);
        put("prize", 35);
        put("lottery", 35);
        put("winner", 30);
        put("congratulations", 15);
        put("click", 25);
        put("link", 20);
        put("offer", 15);
        put("free", 15);
        put("suspended", 30);
        put("blocked", 30);
    }};

    public static MessageResult analyze(String text) {
        if (text == null || text.isEmpty()) {
            return new MessageResult("", 0, "Low", "No message provided.", System.currentTimeMillis());
        }

        String lowerText = text.toLowerCase();
        int score = 0;
        List<String> detectedFeatures = new ArrayList<>();

        // 1. Keyword Scoring
        for (Map.Entry<String, Integer> entry : WEIGHTS.entrySet()) {
            if (lowerText.contains(entry.getKey())) {
                score += entry.getValue();
                detectedFeatures.add("'" + entry.getKey() + "'");
            }
        }

        // 2. Pattern Detection: Links
        Pattern linkPattern = Pattern.compile("(https?://|www\\.|bit\\.ly/|t\\.co/)[^\\s]+");
        Matcher linkMatcher = linkPattern.matcher(lowerText);
        if (linkMatcher.find()) {
            score += 30;
            detectedFeatures.add("suspicious link");
        }

        // 3. Pattern Detection: Phone Numbers (e.g., +1-234-567-890)
        Pattern phonePattern = Pattern.compile("\\+?\\d[\\d -]{7,15}\\d");
        Matcher phoneMatcher = phonePattern.matcher(lowerText);
        if (phoneMatcher.find()) {
            score += 15;
            detectedFeatures.add("phone number");
        }

        // Cap score at 100
        int probability = Math.min(score, 100);
        
        String riskLevel;
        if (probability < 30) riskLevel = "Low";
        else if (probability < 70) riskLevel = "Medium";
        else riskLevel = "High";

        StringBuilder explanation = new StringBuilder("This message is flagged because it contains ");
        if (detectedFeatures.isEmpty()) {
            explanation = new StringBuilder("No common fraud patterns detected.");
        } else {
            for (int i = 0; i < detectedFeatures.size(); i++) {
                explanation.append(detectedFeatures.get(i));
                if (i < detectedFeatures.size() - 2) explanation.append(", ");
                else if (i == detectedFeatures.size() - 2) explanation.append(" and ");
            }
            explanation.append(".");
        }

        return new MessageResult(text, probability, riskLevel, explanation.toString(), System.currentTimeMillis());
    }
}
