package com.example.smartmessagefrauddetection.model;

import androidx.room.Entity;
import androidx.room.PrimaryKey;

@Entity(tableName = "scanned_messages")
public class ScannedMessage {
    @PrimaryKey(autoGenerate = true)
    private int id;
    private String content;
    private String result;
    private double fraudProbability;
    private long timestamp;

    public ScannedMessage(String content, String result, double fraudProbability, long timestamp) {
        this.content = content;
        this.result = result;
        this.fraudProbability = fraudProbability;
        this.timestamp = timestamp;
    }

    // Getters and Setters
    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getContent() { return content; }
    public String getResult() { return result; }
    public double getFraudProbability() { return fraudProbability; }
    public long getTimestamp() { return timestamp; }
}
