package com.example.smartmessagefrauddetection.model;

import androidx.room.Entity;
import androidx.room.PrimaryKey;

@Entity(tableName = "message_history")
public class MessageResult {
    @PrimaryKey(autoGenerate = true)
    private int id;
    
    private String message;
    private int fraudProbability;
    private String riskLevel; // Low, Medium, High
    private String explanation;
    private long timestamp;

    public MessageResult(String message, int fraudProbability, String riskLevel, String explanation, long timestamp) {
        this.message = message;
        this.fraudProbability = fraudProbability;
        this.riskLevel = riskLevel;
        this.explanation = explanation;
        this.timestamp = timestamp;
    }

    // Getters and Setters
    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getMessage() { return message; }
    public int getFraudProbability() { return fraudProbability; }
    public String getRiskLevel() { return riskLevel; }
    public String getExplanation() { return explanation; }
    public long getTimestamp() { return timestamp; }
}
