package com.example.smartmessagefrauddetection;

import android.content.Intent;
import android.os.Bundle;
import android.widget.ImageButton;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

public class AdminActivity extends AppCompatActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_admin);

        ImageButton logoutBtn = findViewById(R.id.adminLogout);
        
        if (logoutBtn != null) {
            logoutBtn.setOnClickListener(v -> {
                Toast.makeText(this, "Admin Logged Out", Toast.LENGTH_SHORT).show();
                startActivity(new Intent(AdminActivity.this, LoginActivity.class));
                finish();
            });
        }
    }
}
